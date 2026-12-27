// Loads world.glb (exported by host3d/game_world.py), upgrades materials, merges static meshes into chunks for fewer draw
// calls, builds the collision BVH and drives the trains on a timetable.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshBVH } from 'three-mesh-bvh';
import { TEX, triplanar } from './textures.js';

const MAT_RULES = [   // material-name prefix -> [texture, metres per repeat, mode]
  ['pfTiles', 'tiles', 2.4], ['granite', 'tiles', 2.4], ['wallTile', 'wallTile', 1.2], ['shaftWall', 'wallTile', 1.2],
  ['asphalt', 'asphalt', 6], ['groundGrass', 'grass', 7], ['ground', 'gravel', 8], ['ballast', 'gravel', 1.6], ['bed', 'concrete', 3],
  ['slab', 'concrete', 3], ['sleeper', 'concrete', 1], ['pfTop', 'concrete', 4], ['paving', 'paving', 3], ['fobDeck', 'concrete', 2],
  ['stairStone', 'concrete', 1.5], ['corr', 'corr', 1.0], ['bld', 'windows', 3.0, 'facade'], ['stationBld', 'windows', 3.4, 'facade'],
  ['stoneSeat', 'concrete', 1.0], ['tunnel', 'concrete', 2.5], ['ceil', 'wallTile', 2.4],
];
function upgradeMaterial(m) {
  if (!m || m.userData.done) return m; m.userData.done = true;
  if (m.isMeshPhysicalMaterial && m.transmission > 0) {     // glass: cheap transparency instead of a transmission pass
    const g = new THREE.MeshStandardMaterial({ color: m.color, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.28, depthWrite: false, envMapIntensity: 1.5 });
    g.name = m.name; g.userData.done = true; return g;
  }
  const n = (m.name || '').split('.')[0];
  for (const [pre, tex, sc, mode] of MAT_RULES) if (n.startsWith(pre)) { triplanar(m, TEX[tex], sc, mode || 'all'); break; }
  if (m.emissiveIntensity !== undefined && m.emissive && m.emissive.getHex() !== 0) m.emissiveIntensity = Math.min(m.emissiveIntensity, 3.0);
  m.envMapIntensity = 0.9;
  return m;
}

// quantized (KHR_mesh_quantization) attributes -> plain float copies, so they can be transformed and merged
function toFloat(attr) {
  const n = attr.count, k = attr.itemSize, a = new Float32Array(n * k);
  for (let i = 0; i < n; i++) { a[i * k] = attr.getX(i); if (k > 1) a[i * k + 1] = attr.getY(i); if (k > 2) a[i * k + 2] = attr.getZ(i); if (k > 3) a[i * k + 3] = attr.getW(i); }
  return new THREE.BufferAttribute(a, k);
}
export async function loadWorld(scene, url, onProgress) {
  const gltf = await new GLTFLoader().loadAsync(url, (e) => onProgress && e.total && onProgress(e.loaded / e.total));
  const root = gltf.scene; root.updateMatrixWorld(true);
  const markers = {}; const trains = {};
  root.traverse((o) => {
    if (/^SPAWN|^AREA_|^STOP_/.test(o.name)) markers[o.name] = o.getWorldPosition(new THREE.Vector3());
    const m = o.name.match(/^TRAIN_(L[APT]|MT)$/); if (m) trains[m[1]] = o;
  });
  const inTrain = (o) => { for (let p = o; p; p = p.parent) if (/^TRAIN_/.test(p.name)) return true; return false; };

  // --- collect static geometry (world space) for rendering chunks + collision
  const buckets = new Map(); const colGeoms = []; const keepAlive = [];
  const tmpM = new THREE.Matrix4();
  root.traverse((o) => {
    if (!o.isMesh) return;
    if (Array.isArray(o.material)) o.material = o.material.map(upgradeMaterial); else o.material = upgradeMaterial(o.material);
    if (inTrain(o)) { o.castShadow = true; o.receiveShadow = true; keepAlive.push(o); return; }
    const noCol = /^NOCOL_|^Sign|^Kiosk|^Name|^NB|^Ind|^PfNo|^Roundel|Hang|Next|^Lin|^TL|^StreetLamp|Wire|^OHE.*(CW|Cat|Dr)/.test(o.name) || o.name.startsWith('COL_') === false && /^(MPax|RP[123])/.test(o.name);
    const colOnly = o.name.startsWith('COL_');
    const insts = o.isInstancedMesh ? o.count : 1;
    for (let k = 0; k < insts; k++) {
      if (o.isInstancedMesh) { o.getMatrixAt(k, tmpM); tmpM.premultiply(o.matrixWorld); } else tmpM.copy(o.matrixWorld);
      const g0 = o.geometry; const g = new THREE.BufferGeometry();
      g.setAttribute('position', toFloat(g0.attributes.position)); g.setAttribute('normal', g0.attributes.normal ? toFloat(g0.attributes.normal) : toFloat(g0.attributes.position));
      g.setAttribute('uv', g0.attributes.uv ? toFloat(g0.attributes.uv) : new THREE.BufferAttribute(new Float32Array(g0.attributes.position.count * 2), 2));
      if (g0.index) g.setIndex(g0.index.clone());
      g.applyMatrix4(tmpM);
      for (const grp of (g0.groups.length ? g0.groups : [{ start: 0, count: g0.index ? g0.index.count : g0.attributes.position.count, materialIndex: 0 }])) {
        const mat = Array.isArray(o.material) ? o.material[grp.materialIndex] : o.material;
        let sub = g;
        if (g0.groups.length > 1) {   // split multi-material meshes
          sub = g.clone(); const idx = g.index.array.slice(grp.start, grp.start + grp.count); sub.setIndex(new THREE.BufferAttribute(idx, 1));
        }
        if (!colOnly) {
          const c = sub.boundingBox || (sub.computeBoundingBox(), sub.boundingBox); const cx = Math.floor((c.min.x + c.max.x) / 2 / 60), cz = Math.floor((c.min.z + c.max.z) / 2 / 60);
          const key = mat.uuid + ':' + cx + ':' + cz; if (!buckets.has(key)) buckets.set(key, { mat, geoms: [], shadow: true }); buckets.get(key).geoms.push(sub.index ? sub.toNonIndexed() : sub);
        }
        if (!noCol) colGeoms.push(sub.index ? sub.toNonIndexed() : sub);
      }
    }
  });
  const world = new THREE.Group(); world.name = 'world';
  for (const { mat, geoms } of buckets.values()) {
    for (const gg of geoms) for (const name of Object.keys(gg.attributes)) if (!['position', 'normal', 'uv'].includes(name)) gg.deleteAttribute(name);
    const merged = mergeGeometries(geoms, false); if (!merged) continue;
    const mesh = new THREE.Mesh(merged, mat); mesh.castShadow = !mat.transparent; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; world.add(mesh);
  }
  scene.add(world);
  for (const t of Object.values(trains)) { const p = t.getWorldPosition(new THREE.Vector3()); const q = t.getWorldQuaternion(new THREE.Quaternion()); scene.add(t); t.position.copy(p); t.quaternion.copy(q); }

  // --- collision BVH
  for (const gg of colGeoms) for (const name of Object.keys(gg.attributes)) if (name !== 'position') gg.deleteAttribute(name);
  const colGeo = mergeGeometries(colGeoms, false); colGeo.boundsTree = new MeshBVH(colGeo, { maxLeafTris: 10 });
  const collider = new THREE.Mesh(colGeo, new THREE.MeshBasicMaterial({ visible: false })); collider.name = 'collider';
  const stats = { drawMeshes: world.children.length, colTris: colGeo.attributes.position.count / 3 };
  return { collider, markers, trains: makeTrains(trains), stats };
}

// --- trains: each runs forward along its own +X, stops at its platforms (front x in world coords), dwells, departs and
// loops round. LP (local on track 2) and MT (metro) can be boarded; LA stops at Avir Nagar only; LT is a through express.
const SPEC = {
  LA: { stops: [83], dwell: 26, cruise: 22, len: 144, half: 1.9, from: -420, to: 1150 },
  LP: { stops: [102, 790], names: ['Avir Nagar', 'Cyber City'], dwell: 24, cruise: 22, len: 185, half: 1.9, from: -420, to: 1150, ride: 'rail' },
  LT: { stops: [], cruise: 26, len: 185, half: 1.9, from: -600, to: 1150 },
  MT: { stops: [600, 240], names: ['Cyber City', 'Avir Chowk'], dwell: 20, cruise: 18, len: 87, half: 1.5, from: 800, to: 95, ride: 'metro' },
};
function makeTrains(T) {
  const out = [];
  for (const [k, o] of Object.entries(T)) {
    const s = SPEC[k]; if (!s) continue;
    const fwd = new THREE.Vector3(1, 0, 0).applyQuaternion(o.quaternion); fwd.y = 0; fwd.normalize(); const sg = Math.sign(fwd.x) || 1;
    const perp = o.position.clone().sub(fwd.clone().multiplyScalar(o.position.dot(fwd)));
    const st = { k, o, fwd, perp, s, sg, stops: s.stops.map((x) => x * sg), from: s.from * sg, to: s.to * sg, next: 0, t: 0, v: s.cruise };
    st.along = k === 'LP' ? st.stops[0] : st.from + 40; st.phase = k === 'LP' ? 'dwell' : 'run';
    out.push(st);
  }
  return out;
}
export function updateTrains(trains, dt) {
  const info = [];
  for (const st of trains) {
    const { s } = st; const brake = 1.1, acc = 0.9; const tgt = st.stops[st.next];
    if (st.phase === 'run') {
      let vmax = s.cruise; if (tgt !== undefined) { const d = tgt - st.along; vmax = Math.min(vmax, Math.sqrt(Math.max(0, 2 * brake * d))); if (d < 0.05) { st.v = 0; st.phase = 'dwell'; st.t = 0; } }
      st.v = Math.min(vmax, st.v + acc * dt);
      if (st.phase === 'run' && st.along > st.to) { st.along = st.from; st.next = 0; st.v = s.cruise; st.looped = true; }
    } else if (st.phase === 'dwell') { st.v = 0; st.t += dt; if (st.t > s.dwell) { st.phase = 'run'; st.next++; st.v = 0.5; } }
    st.along += st.v * dt;
    st.o.position.copy(st.perp).addScaledVector(st.fwd, st.along);
    const label = { LA: 'AVIR FAST  (T1)', LP: 'AVIR LOCAL (T2)', LT: 'EXPRESS', MT: 'METRO A1' }[st.k];
    let eta;
    if (st.phase === 'dwell') eta = `at ${s.names ? s.names[st.next] : 'Avir Nagar'} · leaves in ${Math.max(0, Math.ceil(s.dwell - st.t))}s`;
    else if (tgt !== undefined) eta = `→ ${s.names ? s.names[st.next] : 'Avir Nagar'} ${Math.round(Math.max(0, tgt - st.along))} m`;
    else eta = 'running';
    info.push(`${label.padEnd(16)} ${eta}`);
  }
  return info;
}
// where a stopped train's doorway is (for boarding), in world space; side = +1 means the platform is on the train's left
export function trainLocal(st, p) {
  const rel = p.clone().sub(st.o.position); const along = rel.dot(st.fwd); const lat = rel.x * -st.fwd.z + rel.z * st.fwd.x;
  return { along, lat };                       // along < 0 is behind the front; lat > 0 to the train's left
}
export function pushOutOfTrains(trains, p) {
  for (const st of trains) {
    const { along, lat } = trainLocal(st, p); const h = st.s.half;
    if (along < 0.5 && along > -st.s.len && Math.abs(lat) < h + 0.3 && p.y > st.o.position.y - 1 && p.y < st.o.position.y + 4.5) {
      const sgn = Math.sign(lat) || 1; const push = h + 0.32 - Math.abs(lat); p.x += -st.fwd.z * sgn * push; p.z += st.fwd.x * sgn * push;
    }
  }
}

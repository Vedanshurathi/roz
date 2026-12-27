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

export async function loadWorld(scene, url, onProgress) {
  const gltf = await new GLTFLoader().loadAsync(url, (e) => onProgress && e.total && onProgress(e.loaded / e.total));
  const root = gltf.scene; root.updateMatrixWorld(true);
  const markers = {}; const trains = {};
  root.traverse((o) => {
    if (/^SPAWN|^AREA_/.test(o.name)) markers[o.name] = o.getWorldPosition(new THREE.Vector3());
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
      g.setAttribute('position', g0.attributes.position.clone()); g.setAttribute('normal', g0.attributes.normal ? g0.attributes.normal.clone() : g0.attributes.position.clone());
      g.setAttribute('uv', g0.attributes.uv ? g0.attributes.uv.clone() : new THREE.BufferAttribute(new Float32Array(g0.attributes.position.count * 2), 2));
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

// --- trains: each runs forward along its own +X, stops at its platform, dwells, departs, loops around.
function makeTrains(T) {
  const out = [];
  const spec = { LA: { stopX: 83, dwell: 26, cruise: 22, len: 150 }, LP: { stopX: 102, dwell: 40, cruise: 22, len: 190, start: 'dwell' },
                 LT: { stopX: null, cruise: 26, len: 190 }, MT: { stopX: 240, dwell: 22, cruise: 18, len: 90 } };
  for (const [k, o] of Object.entries(T)) {
    const s = spec[k]; if (!s) continue;
    const fwd = new THREE.Vector3(1, 0, 0).applyQuaternion(o.quaternion); fwd.y = 0; fwd.normalize();
    const base = o.position.clone(); const along0 = base.dot(fwd);
    const stopAlong = s.stopX === null ? null : (k === 'MT' ? -s.stopX : s.stopX) * (fwd.x >= 0 ? 1 : 1);
    const st = { k, o, fwd, base, s, along: s.start === 'dwell' ? (stopAlong ?? along0) : along0 - 260, t: 0, phase: s.start === 'dwell' ? 'dwell' : 'approach', v: s.cruise };
    st.stop = stopAlong === null ? null : (fwd.x >= 0 ? s.stopX : -s.stopX);
    out.push(st);
  }
  return out;
}
export function updateTrains(trains, dt) {
  const info = [];
  for (const st of trains) {
    const { s, fwd } = st; const stopA = st.stop;   // along-coordinate where the front stops
    const brake = 1.1, acc = 0.9;
    if (st.phase === 'approach') {
      if (stopA !== null) {
        const d = stopA - st.along; const vMax = Math.sqrt(Math.max(0, 2 * brake * d));
        st.v = Math.min(s.cruise, vMax); if (d < 0.05) { st.v = 0; st.phase = 'dwell'; st.t = 0; }
      } else st.v = s.cruise;
      if (stopA === null && st.along > 600) st.along = -600;
    } else if (st.phase === 'dwell') { st.v = 0; st.t += dt; if (st.t > s.dwell) st.phase = 'depart'; }
    else if (st.phase === 'depart') {
      st.v = Math.min(s.cruise, st.v + acc * dt);
      if (st.along - stopA > 520) { st.along = stopA - 520; st.phase = 'approach'; st.v = s.cruise; }
    }
    st.along += st.v * dt;
    const perp = st.base.clone().sub(fwd.clone().multiplyScalar(st.base.dot(fwd)));
    st.o.position.copy(perp).addScaledVector(fwd, st.along);
    const name = { LA: 'AVIR FAST · PF 1', LP: 'AVIR SLOW · PF 2', LT: 'EXPRESS (no stop)', MT: 'METRO A1 · Avir Chowk' }[st.k];
    const eta = st.phase === 'dwell' ? `boarding ${Math.max(0, Math.ceil(s.dwell - st.t))}s` : st.phase === 'approach' ? (stopA === null ? 'passing' : `arriving ${Math.round(Math.max(0, stopA - st.along))} m`) : 'departed';
    info.push(`${name.padEnd(24)} ${eta}`);
  }
  return info;
}

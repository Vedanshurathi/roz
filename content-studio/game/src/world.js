// Loads world.glb (exported by host3d/game_world.py), upgrades materials, merges static meshes into chunks for fewer draw
// calls, builds the collision BVH and drives the trains on a timetable.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshBVH } from 'three-mesh-bvh';
import { TEX, triplanar, GLOBAL } from './textures.js';

const MAT_RULES = [   // material-name prefix -> [texture, metres per repeat, mode]
  ['pfTiles', 'tiles', 2.4], ['granite', 'tiles', 2.4], ['wallTile', 'wallTile', 1.2], ['shaftWall', 'wallTile', 1.2],
  ['asphalt', 'asphalt', 6], ['groundGrass', 'grass', 7], ['ground', 'gravel', 8], ['ballast', 'gravel', 1.6], ['bed', 'concrete', 3],
  ['slab', 'concrete', 3], ['sleeper', 'concrete', 1], ['pfTop', 'concrete', 4], ['paving', 'paving', 3], ['fobDeck', 'concrete', 2],
  ['stairStone', 'concrete', 1.5], ['corr', 'corr', 1.0], ['bld', 'windows', 3.0, 'facade'], ['stationBld', 'windows', 3.4, 'facade'],
  ['Tower', 'windows', 3.2, 'facade'], ['shopWall', 'windows', 3.0, 'facade'],
  ['stoneSeat', 'concrete', 1.0], ['tunnel', 'concrete', 2.5], ['ceil', 'wallTile', 2.4],
];
function upgradeMaterial(m) {
  if (!m || m.userData.done) return m; m.userData.done = true;
  if (m.isMeshPhysicalMaterial && m.transmission > 0) {     // glass: cheap transparency instead of a transmission pass
    const g = new THREE.MeshStandardMaterial({ color: m.color, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.28, depthWrite: false, envMapIntensity: 1.5 });
    g.name = m.name; g.userData.done = true; return g;
  }
  const n = (m.name || '').split('.')[0];
  if (/^(Leaf|LeafLight|dLeaf|tree)$/.test(n)) {        // leaves sway in the wind (world-space chunks: position is world position)
    m.userData.sway = true;
    m.onBeforeCompile = (sh) => { sh.uniforms.uTime = GLOBAL.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float sw = sin(uTime * 1.3 + position.x * 0.21 + position.z * 0.17) * 0.09 + sin(uTime * 2.7 + position.y) * 0.03;
        transformed.x += sw * clamp(position.y - 2.0, 0.0, 6.0) * 0.35; transformed.z += sw * clamp(position.y - 2.0, 0.0, 6.0) * 0.2;`); };
    m.customProgramCacheKey = () => 'sway'; m.needsUpdate = true;
  }
  // real glazing for the neighbour-villa windows: dark reflective glass by day, a warm room glow only after dark
  if (/^NeighbourWindow/.test(n)) {
    m.color.setRGB(0.34, 0.42, 0.52); m.roughness = 0.14; m.metalness = 0.2; if (m.emissive) m.emissive.setRGB(1, 0.78, 0.5);
    m.emissiveIntensity = 0; m.userData.nightGlow = true; m.userData.nightOnly = true; m.envMapIntensity = 1.6;
    triplanar(m, TEX.windows, 1.1, 'all'); m.userData.done = true; return m;   // glass panes + sky reflection by day, warm rooms by night
  }
  if (/Window|Glass|glassDark|Facade/.test(n)) m.userData.nightGlow = true;
  // facade-shader materials carry their lit windows in-shader (uNight); drop any baked white emissive so they don't glare by day
  for (const [pre, tex, sc, mode] of MAT_RULES) if (n.startsWith(pre)) { if ((mode || 'all') === 'facade' && m.emissive) { m.emissive.setRGB(0, 0, 0); m.emissiveIntensity = 0; } triplanar(m, TEX[tex], sc, mode || 'all'); break; }
  // warm plaster walls: pull them off pure white and calm their sky reflection so they stop blowing out at midday
  if (/^PlasterWarmWhite/.test(n)) { m.color.setRGB(0.80, 0.75, 0.66); m.roughness = 0.92; m.envMapIntensity = 0.45; }
  if (/^BoundaryPlaster/.test(n)) { m.color.setRGB(0.70, 0.66, 0.58); m.roughness = 0.95; m.envMapIntensity = 0.4; }
  if (/^(StoneCladding|AccGrey|AccTerracotta)/.test(n)) m.envMapIntensity = 0.5;
  if (/^asphalt/i.test(n)) { if (m.userData.tri) m.color.setRGB(0.85, 0.85, 0.88); else m.color.setRGB(0.2, 0.2, 0.21); }   // mid-grey Indian asphalt, not black
  if (/^groundGrass/.test(n)) m.color.setRGB(0.2, 0.3, 0.11);
  if (m.emissiveIntensity !== undefined && m.emissive && m.emissive.getHex() !== 0) m.emissiveIntensity = Math.min(m.emissiveIntensity, 3.0);
  m.envMapIntensity = 0.9;
  return m;
}

// --- batching: every plain-coloured opaque material (no texture) goes into ONE shared material per 60 m chunk, its colour,
// roughness/metalness and glow carried per vertex. Cuts ~700 draw calls to ~200 and keeps the look.
export const FLAT = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, metalness: 0 }); FLAT.name = 'flatBatch';
FLAT.userData.uEm = { value: 1.0 };
FLAT.onBeforeCompile = (sh) => {
  sh.uniforms.uEm = FLAT.userData.uEm;
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 rm; attribute vec3 em; varying vec2 vRM; varying vec3 vEm;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRM = rm; vEm = em;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uEm; varying vec2 vRM; varying vec3 vEm;')
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vRM.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vRM.y;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vEm * uEm;');
};
function isFlat(m) { return m && m.isMeshStandardMaterial && !m.map && !m.userData.tri && !m.userData.sway && !m.userData.nightGlow && !m.transparent && !m.alphaTest && m !== FLAT; }   // (Blender exports everything double-sided; the batch is front-sided)
function paintFlat(g, m) {
  const n = g.attributes.position.count, col = new Float32Array(n * 3), rm = new Float32Array(n * 2), em = new Float32Array(n * 3);
  const c = m.color, e = m.emissive || new THREE.Color(0), ei = m.emissive ? (m.emissiveIntensity ?? 1) : 0;
  for (let i = 0; i < n; i++) { col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; rm[i * 2] = m.roughness ?? 0.7; rm[i * 2 + 1] = m.metalness ?? 0;
    em[i * 3] = e.r * ei; em[i * 3 + 1] = e.g * ei; em[i * 3 + 2] = e.b * ei; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('rm', new THREE.BufferAttribute(rm, 2)); g.setAttribute('em', new THREE.BufferAttribute(em, 3));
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
  const markers = {}; const trains = {}; const lamps = []; const drives = {}; const doors = {}; const buildings = []; const sheds = [], haltLamps = [], metroLamps = [];
  root.traverse((o) => {

    const m = o.name.match(/^TRAIN_(L[APT]|MT)$/); if (m) trains[m[1]] = o;
    const dm = o.name.match(/^DRIVE_(\w+?)(\.\d+)?$/); if (dm && !drives[dm[1]]) drives[dm[1]] = o;
    const om = o.name.match(/^DOOR_(\w+?)(\.\d+)?$/); if (om && !doors[om[1]]) doors[om[1]] = o;
    if (/^(SPAWN|AREA_|STOP_|DRIVESPOT_)/.test(o.name)) markers[o.name.replace(/\.\d+$/, '')] = o.getWorldPosition(new THREE.Vector3());
    { const hm = o.name.match(/^Villa(Opp|Back|Row)(\d+)GF$/); if (hm) buildings.push({ kind: 'home', name: 'house', seed: { Opp: 0, Back: 20, Row: 40 }[hm[1]] + +hm[2], face: hm[1] === 'Row' ? '+z' : '-z', box: new THREE.Box3().setFromObject(o) }); }
    { const tm = o.name.match(/^Tower(\d+)Podium$/); if (tm) buildings.push({ kind: 'flat', name: 'apartment tower', seed: 60 + +tm[1], box: new THREE.Box3().setFromObject(o) }); }
    { const cm = o.name.match(/^CitySB(-?\d+)$/); if (cm && o.isMesh) buildings.push({ kind: 'flat', name: 'building', seed: 100 + Math.abs(+cm[1]), box: new THREE.Box3().setFromObject(o) }); }
    if (/^(Hob|IslandTop)(\.\d+)?$/.test(o.name)) markers['OBJ_' + o.name.replace(/\.\d+$/, '')] = o.getWorldPosition(new THREE.Vector3());
    if (o.isMesh && /^shedUnder/.test(o.material?.name || '')) sheds.push(new THREE.Box3().setFromObject(o));
    if (o.isMesh && /^HaltPost/.test(o.name)) haltLamps.push(o.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 1.6, 0)));
    if (o.isMesh && /^tunL/.test(o.material?.name || '')) metroLamps.push(o.getWorldPosition(new THREE.Vector3()));
    if (o.isMesh && /LampHead/.test(o.name)) lamps.push(o.getWorldPosition(new THREE.Vector3()));
  });
  const inTrain = (o) => { for (let p = o; p; p = p.parent) if (/^(TRAIN_|DRIVE_|DOOR_)/.test(p.name)) return true; return false; };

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
          const flat = isFlat(mat); const key = (flat ? 'FLAT' : mat.uuid) + ':' + cx + ':' + cz;
          if (!buckets.has(key)) buckets.set(key, { mat: flat ? FLAT : mat, geoms: [], flat });
          const gg = sub.index ? sub.toNonIndexed() : sub; if (flat) paintFlat(gg, mat); buckets.get(key).geoms.push(gg);
        }
        if (!noCol) colGeoms.push(sub.index ? sub.toNonIndexed() : sub);
      }
    }
  });
  const world = new THREE.Group(); world.name = 'world';
  for (const { mat, geoms } of buckets.values()) {
    for (const gg of geoms) for (const name of Object.keys(gg.attributes)) if (!['position', 'normal', 'uv', 'color', 'rm', 'em'].includes(name)) gg.deleteAttribute(name);
    const merged = mergeGeometries(geoms, false); if (!merged) continue;
    const mesh = new THREE.Mesh(merged, mat); mesh.castShadow = !mat.transparent; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; world.add(mesh);
    merged.computeBoundingSphere(); mesh.userData.c = merged.boundingSphere.center.clone(); mesh.userData.r = merged.boundingSphere.radius;
  }
  scene.add(world);
  for (const t of [...Object.values(trains), ...Object.values(doors), ...Object.values(drives)]) { scene.attach(t); }
  for (const t of Object.values(trains)) t.traverse((o) => { if (o.isMesh) o.geometry.computeBoundsTree?.(); });

  // --- collision BVH
  for (const gg of colGeoms) for (const name of Object.keys(gg.attributes)) if (name !== 'position') gg.deleteAttribute(name);
  const colGeo = mergeGeometries(colGeoms, false); colGeo.boundsTree = new MeshBVH(colGeo, { maxLeafTris: 10 });
  const collider = new THREE.Mesh(colGeo, new THREE.MeshBasicMaterial({ visible: false })); collider.name = 'collider';
  const stats = { drawMeshes: world.children.length, flat: [...buckets.values()].filter((b) => b.flat).length, colTris: colGeo.attributes.position.count / 3 };
  if (trains.MT) metroInterior(trains.MT);
  for (const k of ['LP', 'LA']) if (trains[k]) localInterior(trains[k], k === 'LP' ? 9 : 7);
  const grassMeshes = world.children.filter((m) => /grass|lawn/i.test(m.material?.name || ''));
  for (const g of grassMeshes) g.geometry.computeBoundsTree?.();
  return { collider, markers, lamps, drives, doors, buildings, sheds, haltLamps, metroLamps, grassMeshes, trains: makeTrains(trains), stats, root: world };
}
// hide far chunks (phones): world meshes beyond drawDist from the camera are skipped
export function cullWorld(W, cam, drawDist) {
  for (const m of W.root.children) { const c = m.userData.c; if (!c) continue; m.visible = c.distanceTo(cam) - m.userData.r < drawDist; }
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
    st.doors = []; st.doorT = 0; o.traverse((d) => { if (d.isMesh && /Door\d[LR]\d[abc]$/.test(d.name)) st.doors.push({ m: d, x0: d.position.x }); });   // sliding doors: opened while the train dwells
    out.push(st);
  }
  return out;
}
export function updateTrains(trains, dt) {
  const info = [];
  for (const st of trains) {
    const { s } = st; const brake = 1.1, acc = 0.9; const tgt = st.stops[st.next];
    if (st.driver) {        // Avir in the cab: throttle / brake, the stop is scored on how close the train halts to the mark
      const D = st.driver, th = D.throttle || 0; st.msg = null;
      if (st.phase === 'run') {
        if (th > 0.05) st.v = Math.min(s.cruise + 4, st.v + 1.2 * th * dt); else if (th < -0.05) st.v = Math.max(0, st.v - 1.7 * -th * dt); else st.v = Math.max(0, st.v - 0.08 * dt);
        if (tgt !== undefined) { const d = tgt - st.along;
          if (st.v < 0.05 && Math.abs(d) < 12) { st.v = 0; st.phase = 'dwell'; st.t = 0; st.msg = { err: Math.abs(d), name: s.names?.[st.next] }; }
          else if (d < -12) { st.next++; st.msg = { missed: s.names?.[st.next - 1] }; } }
        if (st.along > st.to) { st.along = st.from; st.next = 0; st.v = 0; }
      } else if (st.phase === 'dwell') { st.v = 0; st.t += dt; if (st.t > 4 && th > 0.3) { st.phase = 'run'; st.next++; st.v = 0.3; st.departed = true; } }
      st.along += st.v * dt; st.o.position.copy(st.perp).addScaledVector(st.fwd, st.along); if (st.k === 'MT') TUNNEL.offset.x -= st.v * dt / 30;
      info.push(`METRO A1 (you)   ${tgt !== undefined ? `→ ${s.names?.[st.next] ?? ''} ${Math.round(tgt - st.along)} m` : 'to depot'}`); continue;
    }
    if (st.phase === 'run') {
      let vmax = s.cruise; if (tgt !== undefined) { const d = tgt - st.along; vmax = Math.min(vmax, Math.sqrt(Math.max(0, 2 * brake * d))); if (d < 0.05) { st.v = 0; st.phase = 'dwell'; st.t = 0; } }
      st.v = Math.min(vmax, st.v + acc * dt);
      if (st.phase === 'run' && st.along > st.to) { st.along = st.from; st.next = 0; st.v = s.cruise; st.looped = true; }
    } else if (st.phase === 'dwell') { st.v = 0; st.t += dt; if (st.t > s.dwell) { st.phase = 'run'; st.next++; st.v = 0.5; st.departed = true; } }
    st.along += st.v * dt;
    st.o.position.copy(st.perp).addScaledVector(st.fwd, st.along);
    if (st.doors.length) {   // slide the plug doors open while stopped at a platform, shut again before departing
      const open = st.phase === 'dwell' && st.t > 0.6 && (st.driver ? Math.abs(st.v) < 0.1 : st.t < s.dwell - 2.5) ? 1 : 0;
      st.doorT += (open - st.doorT) * Math.min(1, dt * 2.6);
      if (st.doorT > 0.002) for (const d of st.doors) d.m.position.x = d.x0 + st.doorT * 1.26;
    }
    if (st.k === 'MT') TUNNEL.offset.x -= st.v * dt / 30;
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

// Metro A1 interior (seats, grab poles, ceiling light, floor, windows with tunnel lights streaming past), so riding it
// looks right from inside. Train-local frame: front at the origin, cars towards -x, floor 1.1 m above the rail.
export const TUNNEL = (() => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#0d1118'; g.fillRect(0, 0, 512, 64); g.fillStyle = '#ffe9b0'; for (let x = 0; x < 512; x += 128) g.fillRect(x, 26, 34, 5);
  g.fillStyle = '#26303d'; for (let x = 60; x < 512; x += 64) g.fillRect(x, 0, 4, 64);
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.repeat.set(4, 1); return t;
})();
function mergeGroup(g) {        // interiors: hundreds of boxes -> one mesh per material (a handful of draw calls per train)
  g.updateMatrixWorld(true); const byMat = new Map();
  g.traverse((o) => { if (!o.isMesh) return; const geo = o.geometry.clone().applyMatrix4(o.matrix); for (const k of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(k)) geo.deleteAttribute(k);
    const ng = geo.index ? geo.toNonIndexed() : geo; if (!byMat.has(o.material)) byMat.set(o.material, []); byMat.get(o.material).push(ng); });
  const out = new THREE.Group(); out.name = g.name;
  for (const [m, gs] of byMat) { const mm = new THREE.Mesh(mergeGeometries(gs, false), m); mm.castShadow = false; mm.receiveShadow = true; out.add(mm); }
  return out;
}
function metroInterior(train) {
  train.traverse((o) => { if (o.isMesh) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) m.side = THREE.DoubleSide; });
  const g = new THREE.Group(); g.name = 'MT_interior';
  const floor = new THREE.MeshStandardMaterial({ color: 0x3c4148, roughness: 0.6 }), seat = new THREE.MeshStandardMaterial({ color: 0x1d5bb5, roughness: 0.45 });
  const pole = new THREE.MeshStandardMaterial({ color: 0xffd21a, roughness: 0.3, metalness: 0.6 }), wall = new THREE.MeshStandardMaterial({ color: 0xe9ecef, roughness: 0.5 });
  const lamp = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff6e0, emissiveIntensity: 2.2 });
  const win = new THREE.MeshBasicMaterial({ map: TUNNEL });
  const B = (w, h, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; };
  for (let c = 0; c < 4; c++) {
    const cx = -10.5 - c * 21.8;
    B(20.4, 0.06, 2.7, floor, cx, 1.12, 0); B(20.4, 0.04, 2.6, wall, cx, 3.75, 0); B(18, 0.05, 0.35, lamp, cx, 3.72, 0);
    for (const s of [-1, 1]) {
      B(20.2, 1.3, 0.04, wall, cx, 1.8, s * 1.38); B(20.2, 0.6, 0.04, wall, cx, 3.4, s * 1.38);
      const w = B(19.6, 0.85, 0.02, win, cx, 2.62, s * 1.36); w.material = win;
      for (const sx of [-6.6, 0, 6.6]) { B(3.2, 0.12, 0.5, seat, cx + sx + (s > 0 ? 0 : 0), 1.58, s * 1.05); B(3.2, 0.5, 0.08, seat, cx + sx, 1.9, s * 1.3); }
    }
    for (const px of [-7.8, -2.6, 2.6, 7.8]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 2.6, 8), pole); p.position.set(cx + px, 2.42, 0); g.add(p); }
  }
  const mg = mergeGroup(g); mg.traverse((o) => { if (o.isMesh && o.material === win) o.material = win; }); train.add(mg);
}

// suburban local interior: steel benches facing each other between the doors, yellow grab poles at the doors, ceiling
// fans and tube lights (train-local frame: front at the origin, coaches towards -x every 20.6 m, floor 0.9 m up)
function localInterior(train, cars) {
  train.traverse((o) => { if (o.isMesh) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) m.side = THREE.DoubleSide; });
  const g = new THREE.Group(); g.name = 'local_interior';
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa3ab, roughness: 0.35, metalness: 0.7 }), floor = new THREE.MeshStandardMaterial({ color: 0x55585c, roughness: 0.8 });
  const pole = new THREE.MeshStandardMaterial({ color: 0xffd21a, roughness: 0.3, metalness: 0.5 }), tube = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xf4fff4, emissiveIntensity: 2 });
  const fanM = new THREE.MeshStandardMaterial({ color: 0x2a5d9a, roughness: 0.5 }), wall = new THREE.MeshStandardMaterial({ color: 0xd9dcd6, roughness: 0.6 });
  const B = (w, h, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; };
  for (let c = 0; c < cars; c++) {
    const cx = -10 - c * 20.6;
    B(19.6, 0.06, 3.4, floor, cx, 0.93, 0); B(19.6, 0.04, 3.4, wall, cx, 4.05, 0);
    for (const s of [-1, 1]) { B(19.6, 0.9, 0.04, wall, cx, 1.4, s * 1.78); B(19.6, 0.5, 0.04, wall, cx, 3.75, s * 1.78); }
    for (let k = 0; k < 3; k++) {            // seat bays between the doors: two benches facing each other per side
      const bx = cx - 10 + 0.95 + k * 6.6 + 1.6;
      for (const s of [-1, 1]) for (const o of [-0.9, 0.9]) { B(0.45, 0.06, 1.3, steel, bx + o, 1.38, s * 1.05); B(0.06, 0.5, 1.3, steel, bx + o + Math.sign(o) * 0.22, 1.65, s * 1.05); }
      for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 2.9, 8), pole); p.position.set(cx - 10 + 3.4 + k * 6.6, 2.4, s * 1.55); g.add(p); }
      const f = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.05, 16), fanM); f.position.set(bx, 3.95, 0); g.add(f);
      B(1.2, 0.04, 0.08, tube, bx - 2.0, 4.0, 0.9); B(1.2, 0.04, 0.08, tube, bx - 2.0, 4.0, -0.9);
    }
    B(19.6, 0.05, 0.05, steel, cx, 3.6, 0.55); B(19.6, 0.05, 0.05, steel, cx, 3.6, -0.55);   // overhead grab bars
  }
  train.add(mergeGroup(g));
}

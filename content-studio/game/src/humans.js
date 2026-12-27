// v4 people (humans.glb from host3d/human3d.py): platform crowds as instanced idle figures (one draw call per variant
// per area, so phones stay fast) and animated walkers on the footpaths (skinned clones: Walk / Idle / Phone / Talk).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';

const WALKS = [   // [x0, z0, x1, z1] footpath segments (three.js coords)
  [-125, 1.1, 155, 1.1], [-125, 10.1, 155, 10.1], [470, -1.4, 818, -1.4], [470, 12.6, 588, 12.6], [610, 12.6, 818, 12.6],
  [633.5, 14, 633.5, 128], [646.5, 14, 646.5, 128], [600, -6, 790, -6], [200, 1.1, 260, 1.1], [-60, 151, 80, 151],
  [-70, 148, 70, 148], [590, 139, 790, 139],
];
export async function loadHumans(scene, url, crowd, opts = {}) {
  const g = await new GLTFLoader().loadAsync(url);
  const statics = [], skinned = [];
  g.scene.traverse((o) => { if (/^HSTATIC_\d+$/.test(o.name)) statics.push(o); if (o.isSkinnedMesh && /^HMESH_\d+/.test(o.name)) skinned.push(o); });
  statics.sort((a, b) => +a.name.split('_')[1] - +b.name.split('_')[1]);
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.72 });
  const NV = statics.length - 1;      // the last variant is the RozBazaar delivery rider: not in crowds or walkers
  // --- instanced crowds, grouped by area (Avir Nagar / Avir Chowk / Cyber City ...) so off-screen groups are culled
  const groups = new Map();
  crowd.forEach((c, i) => { if (opts.thin && i % 5 > 2) return; const key = `${Math.floor(c[0] / 120)}:${Math.floor(c[2] / 120)}`; if (!groups.has(key)) groups.set(key, []); groups.get(key).push([c, i]); });
  const dummy = new THREE.Object3D(); let nInst = 0;
  for (const list of groups.values()) {
    const byVar = new Map(); list.forEach(([c, i]) => { const v = (i * 7 + 3) % NV; if (!byVar.has(v)) byVar.set(v, []); byVar.get(v).push(c); });
    for (const [v, cs] of byVar) {
      const geo = statics[v].geometry; const im = new THREE.InstancedMesh(geo, mat, cs.length); im.castShadow = !opts.lowShadow; im.receiveShadow = true;
      cs.forEach((c, k) => { dummy.position.set(c[0], c[1] - 0.0, c[2]); dummy.rotation.set(0, c[3], 0); const s = 0.94 + ((k * 37) % 13) / 100; dummy.scale.setScalar(s); dummy.updateMatrix(); im.setMatrixAt(k, dummy.matrix); });
      im.computeBoundingSphere(); scene.add(im); nInst += cs.length;
    }
  }
  // --- walkers: one skinned clone of the rig per walker, showing a single variant
  const rig = g.scene.getObjectByName('HUMAN_RIG') || g.scene;
  g.scene.updateMatrixWorld(true);
  for (const m of skinned) { let under = false; for (let q = m.parent; q; q = q.parent) if (q === rig) under = true; if (!under) rig.attach(m); }   // every variant under the one rig
  rig.traverse((o) => { if (/^HSTATIC_/.test(o.name)) o.visible = false; });
  const clips = Object.fromEntries(g.animations.map((a) => [a.name, a]));
  const walkers = []; const n = opts.walkers ?? 30;
  for (let i = 0; i < n; i++) {
    const c = skClone(rig); const show = i % NV;
    c.traverse((o) => { if (o.isSkinnedMesh) { const k = +o.name.split('_')[1]; o.visible = k === show; o.material = mat; o.castShadow = true; o.frustumCulled = false; } });
    const w = WALKS[i % WALKS.length]; const len = Math.hypot(w[2] - w[0], w[3] - w[1]);
    const mixer = new THREE.AnimationMixer(c); const walk = mixer.clipAction(clips.Walk); const idle = mixer.clipAction(clips[i % 3 === 0 ? 'Phone' : 'Talk'] || clips.Idle);
    walk.play(); walk.time = Math.random(); scene.add(c);
    walkers.push({ obj: c, show, fem: show >= 9, w, len, s: ((i * 97) % 100) / 100 * len, dir: i % 2 ? 1 : -1, v: 1.15 + (i % 5) * 0.08, off: ((i * 31) % 10 - 5) / 7, mixer, walk, idle, pause: 0, paused: false });
  }
  return { walkers, nInst, rig, mat, clips, crowd: crowd || [], rider: NV, statics };
}
export function updateHumans(H, dt, avoid, cam) {
  for (const c of H.walkers) {
    const near = c.obj.position.distanceToSquared(cam) < 140 * 140; c.obj.visible = near;
    if (c.talking) { const t = c.talking; let d = Math.atan2(t.x - c.obj.position.x, t.z - c.obj.position.z) - c.obj.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); c.obj.rotation.y += d * Math.min(1, dt * 5); if (near) c.mixer.update(dt); continue; }
    if (c.paused) { c.pause -= dt; if (c.pause <= 0) { c.paused = false; c.idle.fadeOut(0.3); c.walk.reset().fadeIn(0.3).play(); } }
    else {
      c.s += c.dir * c.v * dt; if (c.s > c.len) { c.s = c.len; c.dir = -1; } if (c.s < 0) { c.s = 0; c.dir = 1; }
      if (Math.random() < dt * 0.02) { c.paused = true; c.pause = 3 + Math.random() * 5; c.walk.fadeOut(0.3); c.idle.reset().fadeIn(0.3).play(); }
    }
    const [x0, z0, x1, z1] = c.w; const t = c.s / c.len; const dx = (x1 - x0) / c.len * c.dir, dz = (z1 - z0) / c.len * c.dir;
    let x = x0 + (x1 - x0) * t - dz * c.off, z = z0 + (z1 - z0) * t + dx * c.off;
    for (const a of avoid) { const qx = x - a.x, qz = z - a.z, d = Math.hypot(qx, qz); if (d < a.r && Math.abs(a.y - c.obj.position.y) < 3) { x += qx / (d || 1) * (a.r - d); z += qz / (d || 1) * (a.r - d); } }
    const y = (c.w === WALKS[9] || c.w === WALKS[10]) ? 1.335 : (c.w === WALKS[11] ? 1.335 : -0.08);
    c.obj.position.set(x, y, z); const yaw = Math.atan2(dx, dz); let d = yaw - c.obj.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); c.obj.rotation.y += d * Math.min(1, dt * 6);
    if (near) c.mixer.update(dt * (c.paused ? 1 : c.v / 1.2));
  }
}

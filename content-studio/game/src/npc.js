// Traffic (cars, autos, a bus) on lane loops and pedestrians walking the footpaths. Templates come from npc.glb
// (host3d/district.py). Vehicles keep their distance, stop for Avir, and push him aside if he walks into them.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// three.js coordinates: x east, z = -(Blender y). Main street / boulevard centre z = 5.6, avenue centre x = 640.
const LOOPS = {
  main: [[-130, 3.8], [820, 3.8], [820, 7.4], [-130, 7.4]],          // eastbound keeps left (z 3.8), westbound z 7.4
  avenue: [[638, 12], [638, 134], [642, 134], [642, 12]],
};
const WALKS = [   // [x0, z0, x1, z1] footpath segments
  [-125, 1.1, 155, 1.1], [-125, 10.1, 155, 10.1], [470, -1.4, 818, -1.4], [470, 12.6, 588, 12.6], [610, 12.6, 818, 12.6],
  [633.5, 14, 633.5, 128], [646.5, 14, 646.5, 128], [600, -6, 790, -6], [-60, 151, 80, 151], [200, 1.1, 260, 1.1],
];
function loopLen(pts) { let L = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; L += Math.hypot(b[0] - a[0], b[1] - a[1]); } return L; }
function loopAt(pts, s) {
  for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (s <= l) { const t = s / l; return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, dx: (b[0] - a[0]) / l, dz: (b[1] - a[1]) / l }; } s -= l; }
  return loopAt(pts, 0);
}
export async function loadNPC(scene, url, opts = {}) {
  const g = await new GLTFLoader().loadAsync(url); const T = {};
  g.scene.traverse((o) => { if (/^NPC_[A-Za-z]+\d?[A-D]?$/.test(o.name) && !T[o.name]) T[o.name] = o; });   // group (multi-material) or mesh
  const mk = (name) => { const m = T[name].clone(true); m.position.set(0, 0, 0);
    m.traverse((c) => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); scene.add(m); return m; };
  const vehicles = []; const R = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const fleet = [['main', 'NPC_Bus', 0.02, 9, 6.0], ...Array.from({ length: opts.cars ?? 26 }, (_, i) => ['main', i % 3 === 0 ? 'NPC_Auto' : `NPC_Car${'ABCD'[i % 4]}`, (i + 1) / 27, i % 3 === 0 ? 8 : 11, i % 3 === 0 ? 1.6 : 2.4]),
                 ...Array.from({ length: 7 }, (_, i) => ['avenue', i % 2 ? 'NPC_Auto' : `NPC_Car${'BC'[i % 2]}`, i / 7, i % 2 ? 7 : 9, i % 2 ? 1.6 : 2.4])];
  for (const [loop, name, f, vmax, half] of fleet) {
    if (!T[name]) continue; const L = loopLen(LOOPS[loop]);
    vehicles.push({ mesh: mk(name), loop, L, s: f * L, v: vmax * 0.7, vmax: vmax * (0.85 + R() * 0.3), half, honk: 0 });
  }
  const peds = [];
  for (let i = 0; i < (opts.peds ?? 46); i++) {
    const w = WALKS[i % WALKS.length]; const name = `NPC_Ped${i % 8}`; if (!T[name]) continue;
    const len = Math.hypot(w[2] - w[0], w[3] - w[1]);
    peds.push({ mesh: mk(name), w, len, s: R() * len, dir: R() < 0.5 ? 1 : -1, v: 1.1 + R() * 0.5, ph: R() * 6, off: (R() - 0.5) * 1.4 });
  }
  return { vehicles, peds, T };
}
export function updateNPC(N, dt, player) {
  const p = player.root.position;
  for (const loop of Object.keys(LOOPS)) {
    const vs = N.vehicles.filter((v) => v.loop === loop).sort((a, b) => a.s - b.s);
    vs.forEach((v, i) => {
      const ahead = vs[(i + 1) % vs.length]; let gap = (ahead.s - v.s + v.L) % v.L; if (vs.length === 1) gap = 1e9;
      const at = loopAt(LOOPS[loop], v.s);
      // Avir in front of the vehicle within the lane?
      const rx = p.x - at.x, rz = p.z - at.z; const fwd = rx * at.dx + rz * at.dz, lat = Math.abs(-rx * at.dz + rz * at.dx);
      const onRoad = loop === 'main' ? p.z > 2.0 && p.z < 9.2 && p.x > -132 && p.x < 822 : p.x > 637.5 && p.x < 642.5 && p.z > 10;   // carriageway, not the footpath
      let blocked = player.mode === 'walk' && onRoad && Math.abs(p.y) < 3 && fwd > 0 && fwd < v.half + 7 && lat < 1.6;
      const byAvir = blocked;
      for (const o of N.obstacles || []) { const ox = o.x - at.x, oz = o.z - at.z; const of_ = ox * at.dx + oz * at.dz, ol = Math.abs(-ox * at.dz + oz * at.dx); if (of_ > 0 && of_ < v.half + 6 && ol < 1.6) blocked = true; }
      let target = v.vmax; if (gap < v.half + ahead.half + 6) target = Math.min(target, Math.max(0, (gap - v.half - ahead.half - 2) * 0.8));
      if (blocked) { target = 0; if (byAvir && fwd < v.half + 5) v.honk = 1.5; }
      v.v += Math.sign(target - v.v) * Math.min(Math.abs(target - v.v), (target < v.v ? 9 : 2.5) * dt);
      v.s = (v.s + v.v * dt) % v.L;
      const q = loopAt(LOOPS[loop], v.s); v.mesh.position.set(q.x, -0.14, q.z);
      const yaw = Math.atan2(q.dx, q.dz); let d = yaw - v.mesh.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); v.mesh.rotation.y += d * Math.min(1, dt * 5);
      v.honk = Math.max(0, v.honk - dt);
      // push Avir out of the vehicle body
      const ex = p.x - q.x, ez = p.z - q.z; const ax = ex * q.dx + ez * q.dz, az = -ex * q.dz + ez * q.dx;
      const hl = v.half, hw = v.half > 3 ? 1.35 : 1.0;
      if (player.mode === 'walk' && Math.abs(p.y) < 3 && Math.abs(ax) < hl + 0.3 && Math.abs(az) < hw + 0.3) {
        const s = Math.sign(az) || 1; const push = hw + 0.32 - Math.abs(az); p.x += -q.dz * s * push; p.z += q.dx * s * push;
      }
    });
  }
  let honk = N.vehicles.some((v) => v.honk > 1.2);
  for (const c of N.peds) {
    c.s += c.dir * c.v * dt; if (c.s > c.len) { c.s = c.len; c.dir = -1; } if (c.s < 0) { c.s = 0; c.dir = 1; }
    const [x0, z0, x1, z1] = c.w; const t = c.s / c.len; const dx = (x1 - x0) / c.len * c.dir, dz = (z1 - z0) / c.len * c.dir;
    c.ph += dt * c.v * 5.2; const nx = -dz, nz = dx;
    let x = x0 + (x1 - x0) * t + nx * c.off * c.dir, z = z0 + (z1 - z0) * t + nz * c.off * c.dir;
    const qx = x - p.x, qz = z - p.z, dd = Math.hypot(qx, qz); if (dd < 0.7 && Math.abs(p.y) < 3) { x += qx / dd * (0.7 - dd); z += qz / dd * (0.7 - dd); }
    c.mesh.position.set(x, -0.06 + Math.abs(Math.sin(c.ph)) * 0.05, z); c.mesh.rotation.set(0, Math.atan2(dx, dz), Math.sin(c.ph) * 0.05);
  }
  return honk;
}

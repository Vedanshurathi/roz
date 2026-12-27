// v8 "asli" street look: roof water tanks, poles + sagging overhead wires, yellow/black kerbs, vendor carts with
// umbrellas, and wandering cows. All procedural and instanced/merged so it costs only a few draw calls.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const R = (() => { let s = 99; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
function painted(geo, col) { const n = geo.attributes.position.count, c = new Float32Array(n * 3), k = new THREE.Color(col); for (let i = 0; i < n; i++) { c[i * 3] = k.r; c[i * 3 + 1] = k.g; c[i * 3 + 2] = k.b; } geo.setAttribute('color', new THREE.BufferAttribute(c, 3)); return geo; }
function part(geo, col, x, y, z, rx = 0, ry = 0, rz = 0) { geo = geo.index ? geo.toNonIndexed() : geo; geo.rotateX(rx); geo.rotateY(ry); geo.rotateZ(rz); geo.translate(x, y, z); for (const k of Object.keys(geo.attributes)) if (!['position', 'normal'].includes(k)) geo.deleteAttribute(k); return painted(geo, col); }
const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.75 });

// black plastic water tanks on flat roofs found by raycasting down onto the collider
export function roofTanks(scene, collider, avoid) {
  const ray = new THREE.Raycaster(); ray.firstHitOnly = true; const down = new THREE.Vector3(0, -1, 0); const pts = [];
  for (let x = -150; x < 830; x += 8.5) for (let z = -160; z < 200; z += 8.5) {
    if (avoid.some(([ax, az, r]) => Math.hypot(x - ax, z - az) < r)) continue;
    const jx = x + (R() - 0.5) * 4, jz = z + (R() - 0.5) * 4; ray.set(new THREE.Vector3(jx, 120, jz), down); const h = ray.intersectObject(collider)[0];
    if (h && h.point.y > 6.5 && h.point.y < 40 && h.face && Math.abs(h.face.normal.y) > 0.95 && R() < 0.5) pts.push(h.point.clone());
  }
  const tank = mergeGeometries([part(new THREE.CylinderGeometry(0.62, 0.66, 1.25, 14), 0x1d1f22, 0, 0.62, 0), part(new THREE.CylinderGeometry(0.2, 0.2, 0.12, 10), 0x121315, 0, 1.3, 0),
    part(new THREE.BoxGeometry(1.5, 0.12, 1.5), 0x8a8580, 0, 0.06, 0)]);
  const im = new THREE.InstancedMesh(tank, VC, pts.length); const m = new THREE.Object3D();
  pts.forEach((p, i) => { m.position.copy(p); m.rotation.y = R() * 6; m.scale.setScalar(0.8 + R() * 0.5); m.updateMatrix(); im.setMatrixAt(i, m.matrix); });
  im.castShadow = true; im.receiveShadow = true; scene.add(im); return pts.length;
}
// wooden/concrete poles every ~28 m along both kerbs with 3 sagging wires, plus messy cross-street wires
export function streetWires(scene, runs) {
  const poles = []; const v = [];
  const sag = (a, b, h, s) => { const n = 10; for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 1) / n; for (const t of [t0, t1]) { const p = a.clone().lerp(b, t); p.y = h - s * 4 * t * (1 - t); v.push(p.x, p.y, p.z); } } };
  for (const [x0, z0, x1, z1] of runs) {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(L / 28)); let prev = null;
    for (let i = 0; i <= n; i++) {
      const p = new THREE.Vector3(x0 + (x1 - x0) * i / n, 0, z0 + (z1 - z0) * i / n); poles.push(p);
      if (prev) for (let w = 0; w < 3; w++) sag(prev.clone().add(new THREE.Vector3(0, 0, w * 0.18 - 0.18)), p.clone().add(new THREE.Vector3(0, 0, w * 0.18 - 0.18)), 7.1 - w * 0.35, 0.5 + w * 0.15 + R() * 0.3);
      prev = p;
    }
  }
  for (let i = 0; i + 1 < poles.length; i += 3) { const a = poles[i], b = poles.find((q) => Math.abs(q.x - a.x) < 14 && Math.abs(q.z - a.z) > 4 && Math.abs(q.z - a.z) < 14);   // across the street
    if (b && R() < 0.6) sag(a, b, 6.6, 0.9 + R() * 0.6); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
  scene.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0x15161a, transparent: true, opacity: 0.85 })));
  const pg = mergeGeometries([part(new THREE.CylinderGeometry(0.09, 0.13, 7.4, 6), 0x7d7a72, 0, 3.7, 0), part(new THREE.BoxGeometry(0.9, 0.08, 0.08), 0x3a3a3a, 0, 7.05, 0), part(new THREE.BoxGeometry(0.35, 0.45, 0.3), 0x5a5d60, 0, 4.6, 0.15)]);
  const im = new THREE.InstancedMesh(pg, VC, poles.length); const m = new THREE.Object3D();
  poles.forEach((p, i) => { m.position.set(p.x, -0.1, p.z); m.rotation.y = Math.PI / 2; m.updateMatrix(); im.setMatrixAt(i, m.matrix); }); im.castShadow = true; scene.add(im);
  return poles.length;
}
// painted kerb stones, alternating yellow / black (gaps at gates and junctions)
export function kerbs(scene, runs, gaps) {
  const geo = new THREE.BoxGeometry(0.98, 0.2, 0.22); const ms = []; const cols = [];
  for (const [x0, z0, x1, z1] of runs) { const L = Math.hypot(x1 - x0, z1 - z0); const n = Math.floor(L);
    for (let i = 0; i < n; i++) { const x = x0 + (x1 - x0) * (i + 0.5) / n, z = z0 + (z1 - z0) * (i + 0.5) / n; if (gaps.some(([gx, gz, r]) => Math.hypot(x - gx, z - gz) < r)) continue;
      ms.push([x, z, Math.atan2(x1 - x0, z1 - z0) + Math.PI / 2]); cols.push(i % 2 ? 0x1b1b1b : 0xf2c21b); } }
  const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.6 }), ms.length); const m = new THREE.Object3D(); const c = new THREE.Color();
  ms.forEach(([x, z, r], i) => { m.position.set(x, -0.06, z); m.rotation.y = r; m.updateMatrix(); im.setMatrixAt(i, m.matrix); im.setColorAt(i, c.set(cols[i])); });
  im.receiveShadow = true; scene.add(im); return ms.length;
}
// street vendor carts: wooden cart, steel pots, a striped umbrella, a hanging board; merged into one mesh
export function vendorCarts(scene, spots) {
  const parts = []; const umb = [0xe94b3c, 0x2f8f5b, 0xf2a71b, 0x2f6fd6];
  spots.forEach(([x, z, yaw], k) => {
    const g = []; const c = Math.cos(yaw), s = Math.sin(yaw); const P = (geo, col, lx, y, lz, rx = 0, rz = 0) => { const gg = part(geo, col, 0, 0, 0, rx, 0, rz); gg.rotateY(yaw); gg.translate(x + lx * c + lz * s, y, z - lx * s + lz * c); g.push(gg); };
    P(new THREE.BoxGeometry(1.8, 0.12, 0.9), 0x8a5a33, 0, 0.9, 0); P(new THREE.BoxGeometry(1.8, 0.55, 0.06), 0xb5773f, 0, 0.62, 0.44); P(new THREE.BoxGeometry(1.8, 0.55, 0.06), 0xb5773f, 0, 0.62, -0.44);
    for (const sx of [-0.7, 0.7]) P(new THREE.CylinderGeometry(0.28, 0.28, 0.07, 14), 0x222222, sx, 0.3, 0.48, Math.PI / 2, 0);
    P(new THREE.CylinderGeometry(0.17, 0.15, 0.3, 12), 0xc9ccd0, -0.4, 1.11, 0); P(new THREE.CylinderGeometry(0.13, 0.13, 0.22, 12), 0xd8a24a, 0.1, 1.07, 0.15); P(new THREE.BoxGeometry(0.5, 0.18, 0.35), 0xf3e2a8, 0.55, 1.05, -0.1);
    P(new THREE.CylinderGeometry(0.025, 0.025, 1.6, 6), 0x666666, 0, 1.75, 0);
    for (let i = 0; i < 8; i++) { const seg = new THREE.ConeGeometry(1.25, 0.45, 2, 1, true, i * Math.PI / 4, Math.PI / 4); P(seg, i % 2 ? 0xf4f1e8 : umb[k % 4], 0, 2.65, 0); }
    P(new THREE.BoxGeometry(1.0, 0.32, 0.04), 0xffe14d, 0, 1.38, 0.47);
    parts.push(...g);
  });
  const mesh = new THREE.Mesh(mergeGeometries(parts), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, side: THREE.DoubleSide }));
  mesh.castShadow = true; mesh.receiveShadow = true; scene.add(mesh); return mesh;
}
// cows: low-poly body built from primitives, wander slowly along the roadside, stop traffic, swish their heads
function cowGeo(body) {
  const g = [part(new THREE.BoxGeometry(0.62, 0.62, 1.45), body, 0, 1.05, 0), part(new THREE.BoxGeometry(0.42, 0.3, 0.5), body, 0, 1.4, 0.2),        // body + hump
    part(new THREE.BoxGeometry(0.3, 0.14, 0.9), 0xf0e8dc, 0, 0.72, 0.05)];                                                                                   // dewlap/belly
  for (const [x, z] of [[-0.2, 0.55], [0.2, 0.55], [-0.2, -0.55], [0.2, -0.55]]) { g.push(part(new THREE.CylinderGeometry(0.07, 0.06, 0.78, 6), body, x, 0.4, z)); g.push(part(new THREE.BoxGeometry(0.12, 0.08, 0.14), 0x2a2420, x, 0.04, z)); }
  g.push(part(new THREE.CylinderGeometry(0.02, 0.03, 0.7, 5), body, 0, 0.85, -0.78, 0.35));
  return mergeGeometries(g);
}
function cowHead(body) {
  return mergeGeometries([part(new THREE.BoxGeometry(0.3, 0.32, 0.5), body, 0, 0, 0.22), part(new THREE.BoxGeometry(0.24, 0.16, 0.12), 0xd9a9a0, 0, -0.08, 0.5),
    part(new THREE.ConeGeometry(0.04, 0.26, 6), 0xd8cfc0, -0.13, 0.25, 0.05, 0, 0, 0.5), part(new THREE.ConeGeometry(0.04, 0.26, 6), 0xd8cfc0, 0.13, 0.25, 0.05, 0, 0, -0.5),
    part(new THREE.BoxGeometry(0.18, 0.06, 0.08), body, -0.2, 0.08, 0.05), part(new THREE.BoxGeometry(0.18, 0.06, 0.08), body, 0.2, 0.08, 0.05),
    part(new THREE.SphereGeometry(0.035, 6, 4), 0x111111, -0.13, 0.06, 0.38), part(new THREE.SphereGeometry(0.035, 6, 4), 0x111111, 0.13, 0.06, 0.38)]);
}
export class Cows {
  constructor(scene, paths) {
    this.list = []; const bodies = [0xefe9df, 0xd9cbb3, 0xf6f2ea, 0x9a7b5f];
    paths.forEach((w, i) => {
      const col = bodies[i % 4]; const g = new THREE.Group(); const b = new THREE.Mesh(cowGeo(col), VC); const h = new THREE.Mesh(cowHead(col), VC); h.position.set(0, 1.35, 0.72);
      b.castShadow = h.castShadow = true; g.add(b, h); scene.add(g);
      this.list.push({ g, h, w, len: Math.hypot(w[2] - w[0], w[3] - w[1]), s: R() * Math.hypot(w[2] - w[0], w[3] - w[1]), dir: R() < 0.5 ? 1 : -1, ph: R() * 6, rest: R() * 6, walk: false });
    });
  }
  update(dt, p) {
    for (const c of this.list) {
      c.ph += dt; c.rest -= dt; if (c.rest <= 0) { c.walk = !c.walk; c.rest = c.walk ? 5 + R() * 8 : 4 + R() * 10; if (R() < 0.3) c.dir *= -1; }
      if (c.walk) { c.s += c.dir * 0.45 * dt; if (c.s > c.len || c.s < 0) { c.dir *= -1; c.s = Math.max(0, Math.min(c.len, c.s)); } }
      const [x0, z0, x1, z1] = c.w, t = c.s / c.len; const x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t;
      const dx = Math.hypot(p.x - x, p.z - z); let ax = 0, az = 0; if (dx < 1.3) { ax = (p.x - x) / dx * (1.3 - dx); az = (p.z - z) / dx * (1.3 - dx); p.x += ax; p.z += az; }   // Avir can't walk through a cow
      c.g.position.set(x, -0.1 + (c.walk ? Math.abs(Math.sin(c.ph * 4)) * 0.025 : 0), z);
      const yaw = Math.atan2((x1 - x0) * c.dir, (z1 - z0) * c.dir); let d = yaw - c.g.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); c.g.rotation.y += d * Math.min(1, dt * 1.5);
      c.h.rotation.x = c.walk ? Math.sin(c.ph * 4) * 0.06 : 0.35 + Math.sin(c.ph * 0.7) * 0.12;      // grazing nod when standing
      c.h.rotation.y = Math.sin(c.ph * 0.5) * 0.3;
    }
  }
  positions() { return this.list.map((c) => c.g.position); }
}

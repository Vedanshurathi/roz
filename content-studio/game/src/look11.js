// v11: real entrances on every enterable building (door frame + opening door, porch steps, wall lamps, nameplate,
// doormat, planters; glass doors + block sign + guard on apartment blocks), a pulsing ring on the nearest door, grass
// tufts on the lawns around Avir, platform tube lights for the railway sheds, crowded local / metro coaches, and the
// city bus (AVIR BUS 1) with stops along the main road.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLOBAL } from './textures.js';

const R = (() => { let s = 11; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55 });
function col(g, c) { g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) { a[i * 3] = k.r; a[i * 3 + 1] = k.g; a[i * 3 + 2] = k.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; }
function place(g, x, y, z, ry) { g.rotateY(ry); g.translate(x, y, z); return g; }
const SURNAMES = ['Sharma', 'Verma', 'Gupta', 'Iyer', 'Khan', 'Reddy', 'Mehta', 'Singh', 'Nair', 'Joshi', 'Das', 'Kapoor', 'Patel', 'Bose', 'Rao', 'Malhotra'];

export class Entrances {
  constructor(scene, doors, statics) {
    this.doors = doors; this.leaves = []; const parts = [], plates = [], glow = [];
    // nameplate atlas: 8 x 10 cells
    const atlas = document.createElement('canvas'); atlas.width = 1024; atlas.height = 640; const ag = atlas.getContext('2d'); const cw = 128, ch = 64;
    const wood = new THREE.MeshStandardMaterial({ color: 0x6b3d22, roughness: 0.45 }), glass = new THREE.MeshStandardMaterial({ color: 0x9ec9e6, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.45 });
    const woodGeo = new THREE.BoxGeometry(1.1, 2.25, 0.06); woodGeo.translate(0.55, 1.125, 0); const glassGeo = new THREE.BoxGeometry(0.85, 2.3, 0.04); glassGeo.translate(0.425, 1.15, 0);
    const homes = doors.filter((d) => d.kind === 'home'), flats = doors.filter((d) => d.kind !== 'home');
    this.wood = new THREE.InstancedMesh(woodGeo, wood, homes.length); this.glass = new THREE.InstancedMesh(glassGeo, glass, flats.length * 2);
    let hi = 0, fi = 0;
    doors.forEach((d, i) => {
      const o = d.out, ry = Math.atan2(o.x, o.z); const fx = d.p.x - o.x * 0.68, fz = d.p.z - o.z * 0.68, y = d.p.y;   // facade plane
      const sideX = Math.cos(ry), sideZ = -Math.sin(ry);                                                              // along the wall
      const P = (geo, c, lx, ly, lz) => { parts.push(place(col(geo, c), 0, 0, 0, 0)); const g = parts[parts.length - 1]; g.translate(lx, ly, lz); g.rotateY(ry); g.translate(fx, y, fz); };
      const cell = i % 80, cx = (cell % 8) * cw, cy = Math.floor(cell / 8) * ch;
      if (d.kind === 'home') {
        P(new THREE.BoxGeometry(1.5, 0.12, 0.2), 0x3b2416, 0, 2.36, 0.06); for (const s of [-1, 1]) P(new THREE.BoxGeometry(0.12, 2.42, 0.2), 0x3b2416, s * 0.69, 1.21, 0.06);   // frame
        P(new THREE.BoxGeometry(2.2, 0.16, 1.0), 0xb9b2a6, 0, 0.08, 0.55); P(new THREE.BoxGeometry(1.8, 0.16, 0.6), 0xc9c2b6, 0, 0.0, 1.2);                                         // steps
        P(new THREE.BoxGeometry(0.9, 0.02, 0.55), 0x8a3b2b, 0, 0.17, 0.6);                                                                                                       // doormat
        for (const s of [-1, 1]) { P(new THREE.BoxGeometry(0.34, 0.44, 0.34), 0xb5643a, s * 1.25, 0.16, 0.7); P(new THREE.SphereGeometry(0.3, 8, 6), 0x3f7a35, s * 1.25, 0.82, 0.7);    // planters
          P(new THREE.BoxGeometry(0.14, 0.22, 0.12), 0x222222, s * 0.98, 2.05, 0.1); glow.push([fx + sideX * s * 0.98 + o.x * 0.18, y + 2.0, fz + sideZ * s * 0.98 + o.z * 0.18]); }
        const fam = SURNAMES[(d.seed * 7) % SURNAMES.length]; ag.fillStyle = '#c9a227'; ag.fillRect(cx + 2, cy + 2, cw - 4, ch - 4); ag.fillStyle = '#2b1a08'; ag.font = 'bold 22px serif'; ag.textAlign = 'center';
        ag.fillText(`${['A', 'B', 'C'][d.seed % 3]}-${10 + (d.seed % 40)}`, cx + cw / 2, cy + 26); ag.font = 'italic 17px serif'; ag.fillText(`${fam} Niwas`, cx + cw / 2, cy + 50);
        plates.push([d, cell, ry, fx + sideX * 1.05 + o.x * 0.04, y + 1.55, fz + sideZ * 1.05 + o.z * 0.04, 0.42, 0.21]);
        const m = new THREE.Object3D(); m.position.set(fx - sideX * 0.55 + o.x * 0.08, y + 0.14, fz - sideZ * 0.55 + o.z * 0.08); m.rotation.y = ry; m.updateMatrix(); this.wood.setMatrixAt(hi, m.matrix);
        this.leaves.push({ d, mesh: this.wood, idx: hi, base: m.matrix.clone(), pos: m.position.clone(), ry, open: 0, target: 0, sign: 1 }); hi++;
      } else {
        P(new THREE.BoxGeometry(2.4, 0.14, 0.16), 0x55595e, 0, 2.5, 0.05); for (const s of [-1, 1]) P(new THREE.BoxGeometry(0.12, 2.56, 0.16), 0x55595e, s * 1.0, 1.28, 0.05);
        P(new THREE.BoxGeometry(3.4, 0.18, 1.9), 0xe9e6df, 0, 2.95, 0.95); P(new THREE.BoxGeometry(3.0, 0.14, 1.6), 0xb9b4aa, 0, 0.0, 0.8);                                       // canopy + plinth
        for (const s of [-1, 1]) { P(new THREE.BoxGeometry(0.5, 0.5, 0.5), 0x9a9a9a, s * 1.7, 0.0, 1.3); P(new THREE.ConeGeometry(0.32, 0.9, 8), 0x2f6b30, s * 1.7, 0.95, 1.3); }
        glow.push([fx + o.x * 1.2, y + 2.85, fz + o.z * 1.2]);
        ag.fillStyle = '#1d3b6b'; ag.fillRect(cx + 2, cy + 2, cw - 4, ch - 4); ag.fillStyle = '#fff'; ag.font = 'bold 24px system-ui'; ag.textAlign = 'center'; ag.fillText(`BLOCK ${'ABCDEFGHJK'[d.seed % 10]}`, cx + cw / 2, cy + 30);
        ag.font = '15px system-ui'; ag.fillText(d.name === 'apartment tower' ? 'Avir Heights' : 'Nagar Apts', cx + cw / 2, cy + 52);
        plates.push([d, cell, ry, fx + o.x * 1.88, y + 2.82, fz + o.z * 1.88, 1.4, 0.7]);
        const leaf = (k, s) => { const m = new THREE.Object3D(); m.position.set(fx + sideX * s * 0.86 + o.x * 0.06, y + 0.07, fz + sideZ * s * 0.86 + o.z * 0.06); m.rotation.y = ry + (s > 0 ? Math.PI : 0); m.updateMatrix(); this.glass.setMatrixAt(k, m.matrix);
          return { d, mesh: this.glass, idx: k, base: m.matrix.clone(), pos: m.position.clone(), ry: m.rotation.y, open: 0, target: 0, sign: s > 0 ? -1 : 1 }; };
        this.leaves.push(leaf(fi * 2, -1), leaf(fi * 2 + 1, 1)); fi++;
        if (statics && d.seed % 2 === 0) { const s = statics[3]; if (s) { const g = new THREE.Mesh(s.geometry, s.material); g.position.set(fx + sideX * 2.3 + o.x * 1.3, y + 0.07, fz + sideZ * 2.3 + o.z * 1.3); g.rotation.y = ry; scene.add(g); } }   // security guard
      }
    });
    this.wood.castShadow = true; this.glass.renderOrder = 2; scene.add(this.wood, this.glass);
    const mesh = new THREE.Mesh(mergeGeometries(parts), VC); mesh.castShadow = true; mesh.receiveShadow = true; scene.add(mesh);
    // nameplates / block signs from the atlas (one draw call)
    const tex = new THREE.CanvasTexture(atlas); tex.colorSpace = THREE.SRGBColorSpace; const pg = [];
    for (const [, cell, ry, x, y, z, w, h] of plates) { const g = new THREE.PlaneGeometry(w, h); const uv = g.attributes.uv; const u0 = (cell % 8) / 8, v0 = 1 - (Math.floor(cell / 8) + 1) / 10;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, u0 + uv.getX(i) / 8, v0 + uv.getY(i) / 10); g.rotateY(ry); g.translate(x, y, z); pg.push(g); }
    if (pg.length) scene.add(new THREE.Mesh(mergeGeometries(pg), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.15 })));
    // wall lamps glow (bright at night)
    const lg = mergeGeometries(glow.map(([x, y, z]) => { const g = new THREE.SphereGeometry(0.09, 8, 6); g.translate(x, y, z); return g; }));
    this.lampMat = new THREE.MeshStandardMaterial({ color: 0xfff0c8, emissive: 0xffc070, emissiveIntensity: 1 }); scene.add(new THREE.Mesh(lg, this.lampMat)); this.lampPos = glow.map((g) => new THREE.Vector3(...g));
    // pulsing ring on the ground at the nearest door
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.62, 32), new THREE.MeshBasicMaterial({ color: 0xffc94a, transparent: true, opacity: 0.8, depthWrite: false })); this.ring.rotation.x = -Math.PI / 2; this.ring.visible = false; scene.add(this.ring);
    this.wood.instanceMatrix.needsUpdate = true; this.glass.instanceMatrix.needsUpdate = true;
  }
  open(d, on = true) { for (const l of this.leaves) if (l.d === d) l.target = on ? 1 : 0; }
  update(dt, p, night, extra = []) {
    let best = null, bd = 9; for (const d of [...this.doors, ...extra]) { const k = Math.hypot(d.p.x - p.x, d.p.z - p.z); if (k < bd && Math.abs(d.p.y - p.y) < 3) { bd = k; best = d; } }
    this.ring.visible = !!best; if (best) { this.ring.position.set(best.p.x, best.p.y + 0.2, best.p.z); const s = 1 + 0.12 * Math.sin(performance.now() / 260); this.ring.scale.setScalar(s); this.ring.material.opacity = 0.45 + 0.35 * (1 - bd / 9); }
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    for (const l of this.leaves) { if (Math.abs(l.target - l.open) < 0.001) continue; l.open += Math.sign(l.target - l.open) * Math.min(Math.abs(l.target - l.open), dt * 2.6);
      q.setFromAxisAngle(up, l.ry + l.sign * 1.6 * l.open); m.compose(l.pos, q, one); l.mesh.setMatrixAt(l.idx, m); l.mesh.instanceMatrix.needsUpdate = true; }
    this.lampMat.emissiveIntensity = 0.4 + 3.2 * night;
  }
}

// grass tufts: thin blades instanced on the grass around Avir, re-scattered as he moves; they sway in the wind
export class Grass {
  constructor(scene, grassMeshes, n, collider) {
    this.meshes = grassMeshes; this.collider = collider; this.n = n; this.center = new THREE.Vector3(1e9, 0, 0); this.ray = new THREE.Raycaster(); this.ray.firstHitOnly = true; this.queue = 0;
    const blades = []; for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + R(), h = 0.28 + R() * 0.22, w = 0.035; const g = new THREE.BufferGeometry();
      const bx = Math.cos(a) * 0.06, bz = Math.sin(a) * 0.06, tx = Math.cos(a) * 0.16, tz = Math.sin(a) * 0.16;
      g.setAttribute('position', new THREE.Float32BufferAttribute([bx - w, 0, bz, bx + w, 0, bz, tx, h, tz], 3)); g.setAttribute('color', new THREE.Float32BufferAttribute([0.18, 0.3, 0.08, 0.18, 0.3, 0.08, 0.55, 0.72, 0.25], 3)); g.computeVertexNormals(); blades.push(g); }
    const geo = mergeGeometries(blades); const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide });
    mat.onBeforeCompile = (sh) => { sh.uniforms.uTime = GLOBAL.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vec4 gw = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); float sw = sin(uTime * 1.7 + gw.x * 0.35 + gw.z * 0.25) * 0.07 + sin(uTime * 3.1 + gw.x) * 0.02;
        transformed.x += sw * position.y * 3.0; transformed.z += sw * position.y * 1.5;`); };
    this.im = new THREE.InstancedMesh(geo, mat, n); this.im.count = 0; this.im.frustumCulled = false; this.im.receiveShadow = true; scene.add(this.im);
  }
  update(p) {
    if (!this.meshes.length) return; const r = 26;
    if (this.center.distanceTo(p) > 12) { this.center.copy(p); this.queue = this.n; this.k = 0; this.im.count = 0; }
    if (this.queue <= 0) return; const m = new THREE.Object3D(); let tries = 0;
    while (this.queue > 0 && tries++ < 260) {
      const a = R() * Math.PI * 2, d = Math.sqrt(R()) * r; const x = this.center.x + Math.cos(a) * d, z = this.center.z + Math.sin(a) * d;
      this.ray.set(new THREE.Vector3(x, this.center.y + 6, z), new THREE.Vector3(0, -1, 0)); this.ray.far = 14; const h = this.ray.intersectObjects(this.meshes, false)[0];
      this.queue--; if (!h || h.face?.normal?.y < 0.8) continue;
      if (this.collider) { const c = this.ray.intersectObject(this.collider, false)[0]; if (c && c.point.y > h.point.y + 0.03) continue; }   // roads, paths and kerbs sit above the lawn: no grass there
      m.position.set(x, h.point.y, z); m.rotation.y = R() * 6.3; m.scale.setScalar(0.7 + R() * 0.8); m.updateMatrix(); this.im.setMatrixAt(this.k++, m.matrix); this.im.count = this.k;
    }
    this.im.instanceMatrix.needsUpdate = true;
  }
}

// tube lights under the railway platform sheds (positions also feed the night light pool)
export function shedLights(scene, sheds) {
  const pts = []; const g = [];
  for (const b of sheds) { const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); const y = b.min.y - 0.12;
    for (let x = b.min.x + 3; x < b.max.x - 2; x += 7) { const t = new THREE.BoxGeometry(1.2, 0.05, 0.08); t.translate(x, y, c.z); g.push(t); pts.push(new THREE.Vector3(x, y - 0.3, c.z)); } }
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xf4f8ff, emissiveIntensity: 1.5 });
  if (g.length) scene.add(new THREE.Mesh(mergeGeometries(g), mat)); return { pts, mat };
}

// crowded coaches: standing commuters in the aisles and at the doors, carried along with each train
export function crowdTrains(trains, statics, thin) {
  let n = 0;
  for (const st of trains) {
    if (!st.s.ride) continue; const metro = st.s.ride === 'metro'; const cars = metro ? 4 : Math.round(st.s.len / 20.6); const floor = metro ? 1.12 : 0.94; const half = st.s.half;
    const spots = [];
    for (let c = 0; c < cars; c++) {
      const a0 = metro ? -10.5 - c * 21.8 : -c * 20.6 - 10.3; const len = metro ? 19 : 18.5;
      for (let i = 0; i < (thin ? 4 : 9); i++) { const along = a0 + (R() - 0.5) * len; const lat = (R() < 0.5 ? -1 : 1) * (R() < 0.4 ? half - 0.55 : R() * 0.5); spots.push([along, lat]); }
    }
    const byV = new Map(); spots.forEach((s, i) => { const v = (i * 5 + 2) % Math.max(1, statics.length - 1); if (!byV.has(v)) byV.set(v, []); byV.get(v).push(s); });
    const m = new THREE.Object3D();
    for (const [v, ss] of byV) { const s = statics[v]; const im = new THREE.InstancedMesh(s.geometry, s.material, ss.length);
      ss.forEach(([al, la], k) => { m.position.set(al, floor, la); m.rotation.y = R() * 6.3; m.scale.setScalar(0.95 + R() * 0.1); m.updateMatrix(); im.setMatrixAt(k, m.matrix); });
      im.computeBoundingSphere(); im.castShadow = false; st.o.add(im); n += ss.length; }   // culled with the train when it is off-screen
  }
  return n;
}

// AVIR BUS 1: runs the main-road loop (east on the near lane, U-turn at the far end, west on the other lane, U-turn at
// the west end), stopping at four stops each way; board when it stops, get off at any stop
const STOPS = [[30, 'Avir’s Villa'], [247, 'Avir Chowk Metro'], [520, 'RozBazaar HQ'], [632, 'Cyber City Market']];
const LOOP = [[-130, 3.8], [820, 3.8], [820, 7.4], [-130, 7.4]]; const SEG = LOOP.map((a, i) => { const b = LOOP[(i + 1) % 4]; return Math.hypot(b[0] - a[0], b[1] - a[1]); }); const LL = SEG.reduce((a, b) => a + b, 0);
function at(s) { s = ((s % LL) + LL) % LL; for (let i = 0; i < 4; i++) { if (s <= SEG[i]) { const a = LOOP[i], b = LOOP[(i + 1) % 4], t = s / SEG[i]; return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, dx: (b[0] - a[0]) / SEG[i], dz: (b[1] - a[1]) / SEG[i] }; } s -= SEG[i]; } return { x: LOOP[0][0], z: LOOP[0][1], dx: 1, dz: 0 }; }
export class Bus {
  constructor(scene, tmpl) {
    this.o = new THREE.Group(); const m = tmpl.clone(true); m.traverse((q) => { if (q.isMesh) q.castShadow = true; }); this.o.add(m); scene.add(this.o);
    this.stopS = [...STOPS.map(([x, n]) => [x + 130, n, 1]), ...STOPS.map(([x, n]) => [SEG[0] + SEG[1] + (820 - x), n, -1])].sort((a, b) => a[0] - b[0]);
    this.s = this.stopS[0][0]; this.v = 0; this.i = 1; this.dwell = 6; this.stopName = this.stopS[0][1]; this.dir = 1;
    const parts = [];                                                                    // stop shelters + signs on both footpaths
    for (const [x] of STOPS) for (const [z, f] of [[1.1, 1], [10.1, -1]]) {
      parts.push(place(col(new THREE.BoxGeometry(3.2, 0.08, 1.4), 0x2f6fd6), x, 2.6, z - f * 0.3, 0), place(col(new THREE.BoxGeometry(3.0, 2.0, 0.06), 0xbfd6ee), x, 0.6, z - f * 0.95, 0),
        place(col(new THREE.BoxGeometry(2.4, 0.08, 0.4), 0x8a8f96), x, 0.45, z - f * 0.7, 0), place(col(new THREE.CylinderGeometry(0.05, 0.05, 2.6, 6), 0x555555), x - 1.8, 1.3, z, 0),
        place(col(new THREE.BoxGeometry(0.6, 0.6, 0.05), 0xffc21a), x - 1.8, 2.6, z, 0));
    }
    this.stops = new THREE.Mesh(mergeGeometries(parts), VC); this.stops.castShadow = true; scene.add(this.stops); this.update(0);
  }
  update(dt) {
    if (this.dwell > 0) { this.dwell -= dt; this.v = 0; }
    else {
      const tgt = this.stopS[this.i][0]; let d = tgt - this.s; if (d < 0) d += LL; const want = Math.min(11, Math.sqrt(Math.max(0, 2 * 1.4 * (d - 0.2))));
      this.v += Math.sign(want - this.v) * Math.min(Math.abs(want - this.v), 2.2 * dt); this.s = (this.s + this.v * dt) % LL;
      if (d < 0.3) { this.dwell = 12; this.v = 0; this.stopName = this.stopS[this.i][1]; this.justStopped = true; this.i = (this.i + 1) % this.stopS.length; }
    }
    const q = at(this.s); this.dir = q.dx >= 0 ? 1 : -1; this.q = q;
    this.o.position.set(q.x, -0.14, q.z); const yaw = Math.atan2(q.dx, q.dz); let dy = yaw - this.o.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.o.rotation.y += dy * Math.min(1, dt * 2 + (dt === 0 ? 1 : 0));
  }
  door() { const q = this.q; return new THREE.Vector3(q.x + q.dx * 3.5 + q.dz * 0, 0, q.z + (this.dir > 0 ? -1.5 : 1.5)); }
  seat() { const q = this.q; return new THREE.Vector3(q.x - q.dx * 1.0, 1.15, q.z + (this.dir > 0 ? -0.55 : 0.55)); }
  get x() { return this.q.x; }
  get stopped() { return this.dwell > 0.5; }
}

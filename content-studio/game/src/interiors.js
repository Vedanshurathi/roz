// v10 interiors: every neighbour villa, residential tower, city block and company office can be entered. Walking
// through a door teleports Avir into a furnished room set (built procedurally, merged by vertex colour, with its own
// collision BVH) far from the city, then back out of the same door. Rooms: home (living + dining + kitchen + bedroom),
// flat (compact city apartment), office (company floor with desks, monitors, meeting room, pantry; Unfiltered Studios
// also gets Avir's creator studio).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshBVH } from 'three-mesh-bvh';

export const BASE = new THREE.Vector3(3000, 0, 3000);
const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.02 });
const GLOSS = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.18, metalness: 0.05 });   // polished floors catch the light
const rnd = (seed) => { let s = (seed * 9301 + 49297) % 233280 || 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function viewTex(kind, seed) {     // what you see through the windows: a skyline at golden hour, or society trees
  const R = rnd(seed + 3);
  return canvasTex(512, 256, (g, w, h) => {
    const sky = g.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, '#8fb8e8'); sky.addColorStop(0.65, '#f6d2a2'); sky.addColorStop(1, '#f0b27a'); g.fillStyle = sky; g.fillRect(0, 0, w, h);
    if (kind === 'trees') { for (let i = 0; i < 26; i++) { g.fillStyle = `hsl(${95 + R() * 30},45%,${28 + R() * 14}%)`; g.beginPath(); g.arc(R() * w, h * (0.55 + R() * 0.35), 30 + R() * 40, 0, 7); g.fill(); } return; }
    for (let i = 0; i < 34; i++) { const bw = 20 + R() * 46, bh = 40 + R() * 160, x = R() * w; g.fillStyle = `hsl(${20 + R() * 200},${15 + R() * 25}%,${55 + R() * 25}%)`; g.fillRect(x, h - bh, bw, bh);
      g.fillStyle = 'rgba(40,50,70,.55)'; for (let y = h - bh + 6; y < h - 6; y += 10) for (let xx = x + 4; xx < x + bw - 4; xx += 8) if (R() > 0.3) g.fillRect(xx, y, 4, 5); }
  });
}
function signTex(text, sub, col) {
  return canvasTex(1024, 256, (g, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 110px system-ui'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h * 0.42);
    g.font = '600 40px system-ui'; g.globalAlpha = 0.85; g.fillText(sub, w / 2, h * 0.8); });
}
export function tvTex() {        // the living-room TV plays a cricket match with a live score
  const c = document.createElement('canvas'); c.width = 256; c.height = 144; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; let runs = 142, balls = 0;
  t.userData.tick = (time) => { const g = c.getContext('2d'); g.fillStyle = '#2f8a3a'; g.fillRect(0, 0, 256, 144); g.fillStyle = '#c9a56b'; g.fillRect(110, 20, 36, 100);
    const bx = 128 + Math.sin(time * 3) * 60, by = 70 + Math.cos(time * 2.2) * 30; g.fillStyle = '#fff'; g.beginPath(); g.arc(bx, by, 3, 0, 7); g.fill();
    if (Math.random() < 0.02) { balls++; runs += [0, 1, 1, 2, 4, 6][(Math.random() * 6) | 0]; }
    g.fillStyle = 'rgba(0,0,40,.8)'; g.fillRect(0, 118, 256, 26); g.fillStyle = '#ffd23f'; g.font = 'bold 15px system-ui'; g.fillText(`AVR ${runs}/3  (${16 + (balls / 6 | 0)}.${balls % 6} ov)  LIVE`, 8, 136); t.needsUpdate = true; };
  return t;
}

class Kit {      // collects coloured boxes into one merged mesh (+ a collider) for a room
  constructor() { this.parts = []; this.gloss = []; this.col = []; this.extra = []; this.seats = []; this.spots = {}; this.lights = []; this.people = []; }
  box(w, h, d, col, x, y, z, o = {}) {
    let g = new THREE.BoxGeometry(w, h, d); if (o.ry) g.rotateY(o.ry); g.translate(x, y + h / 2, z); g = g.toNonIndexed(); g.deleteAttribute('uv');
    const n = g.attributes.position.count, c = new Float32Array(n * 3), k = new THREE.Color(col); for (let i = 0; i < n; i++) { c[i * 3] = k.r; c[i * 3 + 1] = k.g; c[i * 3 + 2] = k.b; }
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); (o.gloss ? this.gloss : this.parts).push(g); if (o.solid !== false) this.col.push(g); return g;
  }
  cyl(r, h, col, x, y, z, o = {}) {
    let g = new THREE.CylinderGeometry(o.r2 ?? r, r, h, o.seg || 14); g.translate(x, y + h / 2, z); g = g.toNonIndexed(); g.deleteAttribute('uv');
    const n = g.attributes.position.count, c = new Float32Array(n * 3), k = new THREE.Color(col); for (let i = 0; i < n; i++) { c[i * 3] = k.r; c[i * 3 + 1] = k.g; c[i * 3 + 2] = k.b; }
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); this.parts.push(g); if (o.solid) this.col.push(g); return g;
  }
  plane(w, h, mat, x, y, z, ry = 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry; this.extra.push(m); return m; }
  // a wall from (x0,z0) to (x1,z1) with optional openings [{at, w, h, sill, view}] measured along the wall
  wall(x0, z0, x1, z1, col, H, holes = [], t = 0.16) {
    const L = Math.hypot(x1 - x0, z1 - z0), dx = (x1 - x0) / L, dz = (z1 - z0) / L, ry = Math.atan2(-dz, dx);
    const seg = (a, b, y0, y1) => { if (b - a < 0.02 || y1 - y0 < 0.02) return; const m = (a + b) / 2; this.box(b - a, y1 - y0, t, col, x0 + dx * m, y0, z0 + dz * m, { ry }); };
    const hs = [...holes].sort((p, q) => p.at - q.at); let cur = 0;
    for (const hd of hs) { const a = hd.at - hd.w / 2, b = hd.at + hd.w / 2; seg(cur, a, 0, H); const sill = hd.sill || 0, top = sill + hd.h; seg(a, b, top, H); seg(a, b, 0, sill);
      if (hd.view) { const m = (a + b) / 2; this.plane(hd.w, hd.h, hd.view, x0 + dx * m - dz * 0.09, sill + hd.h / 2, z0 + dz * m + dx * 0.09, ry); this.plane(hd.w, hd.h, hd.view, x0 + dx * m + dz * 0.09, sill + hd.h / 2, z0 + dz * m - dx * 0.09, ry + Math.PI);
        this.box(hd.w + 0.1, 0.06, 0.24, 0xf2f0ea, x0 + dx * m, sill - 0.06, z0 + dz * m, { ry, solid: false }); }
      cur = b; }
    seg(cur, L, 0, H);
  }
  person(statics, k, x, z, yaw, line) { this.people.push({ k, x, z, yaw, line }); }
  build(group, statics) {
    const mesh = new THREE.Mesh(mergeGeometries(this.parts), VC); mesh.castShadow = true; mesh.receiveShadow = true; group.add(mesh);
    if (this.gloss.length) { const gm = new THREE.Mesh(mergeGeometries(this.gloss), GLOSS); gm.receiveShadow = true; group.add(gm); }
    for (const e of this.extra) group.add(e);
    const cg = mergeGeometries(this.col.map((g) => { const c = new THREE.BufferGeometry(); c.setAttribute('position', g.attributes.position); return c; }));
    cg.translate(group.position.x, group.position.y, group.position.z); cg.boundsTree = new MeshBVH(cg); const collider = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ visible: false }));
    for (const p of this.people) { const s = statics[p.k % statics.length]; if (!s) continue; const m = new THREE.Mesh(s.geometry, s.material); m.position.set(p.x, 0, p.z); m.rotation.y = p.yaw; m.castShadow = true; group.add(m); p.obj = m; }
    return collider;
  }
}

const PAL = { walls: [0xf3e9d8, 0xe9f0e6, 0xf6e1d6, 0xe7ecf4, 0xf4ecc9], sofa: [0x7b2d3b, 0x2f4d6f, 0x6b5a3a, 0x3e6b58, 0x8a5a2b], floor: [0xd9cfc2, 0xcfc6b8, 0xe6e0d6, 0xb99c7a] };
function home(K, seed, flat) {
  const R = rnd(seed), wc = PAL.walls[seed % 5], sofa = PAL.sofa[(seed >> 1) % 5], H = 3.1, W = flat ? 10 : 14, D = flat ? 8 : 10, hw = W / 2;
  const view = new THREE.MeshBasicMaterial({ map: viewTex(flat ? 'city' : 'trees', seed), fog: false }); K.views = [view];
  K.box(W, 0.1, D, PAL.floor[seed % 4], 0, -0.1, D / 2, { gloss: true }); K.box(W, 0.1, D, 0xfbfaf6, 0, H, D / 2, { solid: false });
  K.wall(-hw, 0, hw, 0, wc, H, [{ at: hw, w: 1.2, h: 2.2 }, { at: hw - 3.4, w: 1.8, h: 1.3, sill: 0.9, view }]);                       // front wall with the door
  K.wall(-hw, D, hw, D, wc, H, [{ at: 2.2, w: 2.0, h: 1.3, sill: 0.9, view }, { at: W - 2.4, w: 1.6, h: 1.3, sill: 0.9, view }]);
  K.wall(-hw, 0, -hw, D, wc, H, [{ at: D * 0.3, w: 1.6, h: 1.3, sill: 0.9, view }]); K.wall(hw, 0, hw, D, wc, H, [{ at: D * 0.35, w: 1.6, h: 1.3, sill: 0.9, view }]);
  const zb = D * 0.6;                                                                                       // living (front) | bedroom (back-left) | kitchen (back-right)
  K.wall(-hw, zb, -0.6, zb, wc, H, [{ at: hw - 1.15, w: 0.95, h: 2.15 }]); const tvx = -hw + (flat ? 2.2 : 2.6); K.wall(-0.6, zb, -0.6, D, wc, H);
  // living room: L-sofa, coffee table, TV unit, rug, fan, lamp, plants, frames, puja shelf with a diya
  K.box(3.2, 0.42, 0.9, sofa, -hw + 2.4, 0, 0.75); K.box(3.2, 0.5, 0.2, sofa, -hw + 2.4, 0.42, 0.3); K.box(0.9, 0.42, 2.2, sofa, -hw + 0.75, 0, 1.9); K.box(0.2, 0.5, 2.2, sofa, -hw + 0.3, 0.42, 1.9);
  for (let i = 0; i < 3; i++) K.box(0.9, 0.12, 0.7, 0xf2e6cf, -hw + 1.4 + i * 1.0, 0.42, 0.8, { solid: false });
  K.box(2.6, 0.02, 1.9, [0xb5523b, 0x3b5a8a, 0x8a6a2f][seed % 3], -hw + 2.6, 0, 2.2, { solid: false }); K.box(1.2, 0.42, 0.6, 0x5a3b26, -hw + 2.6, 0, 2.2);
  K.box(2.2, 0.5, 0.42, 0x4b3322, tvx, 0, zb - 0.3); const tv = new THREE.MeshBasicMaterial({ map: tvTex() }); K.plane(1.6, 0.9, tv, tvx, 1.25, zb - 0.37, Math.PI); K.box(1.7, 1.0, 0.06, 0x111111, tvx, 0.75, zb - 0.32, { solid: false });
  K.tv = tv;
  K.cyl(0.04, 0.5, 0x777777, -hw + 2.6, H - 0.5, 2.2); K.fan = K.box(1.5, 0.03, 0.16, 0x8a7a66, 0, 0, 0, { solid: false }); K.parts.pop(); K.col.pop();     // fan blades animate separately
  K.box(0.5, 0.9, 0.5, 0x7a4a2a, hw - 0.7, 0, 0.6); K.cyl(0.18, 0.7, 0x3d7a3a, hw - 0.7, 0.9, 0.6, { r2: 0.3 });                                              // plant
  K.box(0.8, 1.0, 0.35, 0xc8a45a, hw - 0.7, 1.1, zb - 0.25, { solid: false }); K.cyl(0.04, 0.05, 0xffa640, hw - 0.7, 1.5, zb - 0.3); K.lights.push([hw - 0.7, 1.7, zb - 0.6, 0xffa640, 2.5]);   // puja shelf + diya
  for (let i = 0; i < 3; i++) K.box(0.5, 0.4, 0.03, [0x6b8fb5, 0xb56b6b, 0x8fb56b][i], -hw + 1.5 + i * 0.8, 1.7, 0.1, { solid: false });                  // family photos
  K.box(0.6, 0.9, 0.3, 0x6b4a2f, hw - 1.6, 0, 0.25); K.lights.push([0, 2.8, 2.2, 0xfff1d8, 9]);                                                               // shoe rack + ceiling light
  // dining in the living room
  K.box(1.6, 0.75, 0.9, 0x6b4527, 1.6, 0, zb - 1.3); for (const [dx, dz] of [[-0.5, -0.65], [0.5, -0.65], [-0.5, 0.65], [0.5, 0.65]]) K.box(0.42, 0.45, 0.42, 0x5a3a22, 1.6 + dx, 0, zb - 1.3 + dz);
  for (const dx of [-0.4, 0, 0.4]) K.cyl(0.13, 0.03, 0xe8e8e8, 1.6 + dx, 0.75, zb - 1.3);
  K.spots.dine = new THREE.Vector3(1.6, 0, zb - 2.2);
  // kitchen (back right): counter, gas stove, sink, fridge, shelves with masala jars
  K.box(hw - 0.4, 0.9, 0.6, 0x8a8f96, (hw - 0.2) / 2 - 0.2, 0, D - 0.4, { gloss: false }); K.box(hw - 0.4, 0.04, 0.62, 0x2b2b2b, (hw - 0.2) / 2 - 0.2, 0.9, D - 0.4);
  K.box(0.7, 0.05, 0.4, 0x111111, 1.6, 0.94, D - 0.4, { solid: false }); for (const dx of [-0.17, 0.17]) K.cyl(0.08, 0.02, 0x333333, 1.6 + dx, 0.99, D - 0.4);
  K.box(0.6, 0.2, 0.4, 0xc0c4c8, 3.2, 0.82, D - 0.4, { solid: false }); K.box(0.75, 1.8, 0.7, 0xd9dde2, hw - 0.6, 0, zb + 0.6); K.box(0.04, 0.5, 0.04, 0x999999, hw - 0.95, 1.0, zb + 0.95, { solid: false });
  for (let i = 0; i < 6; i++) K.cyl(0.06, 0.16, [0xd94f2b, 0xe8b22c, 0x7a3b1f, 0x3a7a2a, 0xc23b4b, 0xf2e6cf][i], 0.6 + i * 0.3, 1.6, D - 0.2);
  K.box(hw - 0.4, 0.04, 0.3, 0x7a5a3a, (hw - 0.2) / 2 - 0.2, 1.55, D - 0.2, { solid: false }); K.spots.stove = new THREE.Vector3(1.6, 0, D - 1.2); K.spots.fridge = new THREE.Vector3(hw - 1.4, 0, zb + 0.6);
  K.lights.push([2.5, 2.8, D - 1.6, 0xffffff, 7]);
  // bedroom (back left): bed, pillows, steel almirah, study table
  const bx = -hw + 2.0; K.box(2.0, 0.45, 2.1, 0x6b4a2f, bx, 0, D - 1.25); K.box(1.9, 0.2, 2.0, [0xe9e2f2, 0xf2e6cf, 0xdde9f2][seed % 3], bx, 0.45, D - 1.25);
  K.box(1.9, 0.08, 1.2, [0x8a2b4b, 0x2b5a8a, 0x5a8a2b][seed % 3], bx, 0.65, D - 1.0, { solid: false }); for (const dx of [-0.45, 0.45]) K.box(0.6, 0.14, 0.35, 0xffffff, bx + dx, 0.65, D - 2.0, { solid: false });
  K.box(2.0, 1.0, 0.1, 0x5a3b26, bx, 0.45, D - 0.2); K.box(1.0, 1.9, 0.55, 0x9aa3ab, -1.3, 0, D - 0.4); K.box(0.02, 1.7, 0.02, 0x333333, -1.3, 0.1, D - 0.68, { solid: false });
  K.spots.bed = new THREE.Vector3(bx + 1.4, 0, D - 1.2); K.lights.push([bx, 2.8, D - 1.6, 0xfff1d8, 6]);
  K.seats.push({ p: new THREE.Vector3(-hw + 2.4, 0.42, 0.75), yaw: 0, tv: true }, { p: new THREE.Vector3(-hw + 1.4, 0.42, 0.75), yaw: 0, tv: true });
  // family: aunty near the kitchen, uncle by the window, maybe a cousin
  K.person(null, 9 + (seed % 8), hw - 2.6, zb + 1.4, -2.4, 'aunty'); K.person(null, [2, 6, 0, 7][seed % 4], -hw + 4.6, 2.6, -2.2, 'uncle');
  if (R() < 0.6) K.person(null, [4, 8, 16, 1][seed % 4], hw - 2.2, 3.6, Math.PI * 0.8, 'cousin');
  return { door: new THREE.Vector3(0, 0, 0.75), out: 'front', W, D };
}
const CO = { roz: ['RozBazaar', 'Fresh sabzi in minutes', '#2fb35a'], unf: ['Unfiltered Studios', 'Avir’s creator studio', '#ff8a1a'], nova: ['Nova Bank', 'Banking for Bharat', '#1e5bd6'],
  bai: ['Bharat AI Labs', 'AI for everyone', '#7a3fd6'], sky: ['Skyline Infotech', 'IT services', '#1aa6c9'], ganga: ['Ganga Motors', 'Electric vehicles', '#c9361a'] };
function office(K, seed, co) {
  const [name, sub, col] = CO[co] || CO.roz; const W = 24, D = 16, H = 3.4, hw = W / 2; const brand = new THREE.Color(col).getHex();
  const view = new THREE.MeshBasicMaterial({ map: viewTex('city', seed + 11), fog: false }); K.views = [view];
  K.box(W, 0.1, D, 0xd8dbe0, 0, -0.1, D / 2, { gloss: true }); K.box(W, 0.1, D, 0xf4f5f6, 0, H, D / 2, { solid: false });
  const glassRun = (n, len) => Array.from({ length: n }, (_, i) => ({ at: (i + 0.5) * len / n, w: len / n - 0.5, h: 2.3, sill: 0.5, view }));
  K.wall(-hw, 0, hw, 0, 0xe9ecef, H, [{ at: 2.5, w: 1.6, h: 2.3 }]); K.wall(-hw, D, hw, D, 0xe9ecef, H, glassRun(6, W)); K.wall(-hw, 0, -hw, D, 0xe9ecef, H, glassRun(4, D)); K.wall(hw, 0, hw, D, 0xe9ecef, H, glassRun(4, D));
  K.box(4.2, 1.1, 0.8, brand, -hw + 4.5, 0, 1.6); K.box(4.4, 0.05, 1.0, 0xf2f2f2, -hw + 4.5, 1.1, 1.6, { solid: false });                                       // reception
  K.plane(5, 1.25, new THREE.MeshBasicMaterial({ map: signTex(name, sub, col) }), -hw + 4.5, 2.4, 0.1, 0);
  const desks = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {                                                                                                     // open office
    const x = -hw + 8 + c * 3.2, z = 4 + r * 3.2; K.box(1.6, 0.74, 0.8, 0xf2efe8, x, 0, z); K.box(1.62, 0.04, 0.82, 0xbfa98a, x, 0.74, z);
    K.box(0.6, 0.38, 0.03, 0x111111, x, 0.95, z - 0.25, { solid: false }); K.box(0.56, 0.32, 0.01, (r + c) % 3 ? 0x2a6fd6 : 0x1c2833, x, 0.98, z - 0.233, { solid: false });
    K.box(0.5, 0.45, 0.5, 0x2b2f38, x, 0, z + 0.75); K.box(0.5, 0.5, 0.08, 0x2b2f38, x, 0.45, z + 1.0, { solid: false }); desks.push(new THREE.Vector3(x, 0.45, z + 0.75));
    K.box(0.3, 0.02, 0.14, 0xdddddd, x, 0.76, z + 0.05, { solid: false });
  }
  K.seats = desks.map((p) => ({ p, yaw: Math.PI, work: true }));
  // meeting room with a glass wall, whiteboard, table
  const glass = new THREE.MeshStandardMaterial({ color: 0x9ec9e6, transparent: true, opacity: 0.25, roughness: 0.05, depthWrite: false });
  K.plane(5, 2.6, glass, hw - 2.7, 1.3, 9.4, 0).material.side = THREE.DoubleSide; K.box(3.6, 0.75, 1.3, 0x3b2b22, hw - 3.2, 0, 12.4); K.box(2.4, 1.2, 0.04, 0xffffff, hw - 3.2, 1.0, D - 0.2, { solid: false });
  for (let i = 0; i < 6; i++) K.box(0.46, 0.45, 0.46, 0x2b2f38, hw - 4.6 + (i % 3) * 1.4, 0, 12.4 + (i < 3 ? -1.0 : 1.0));
  // pantry: coffee machine, water cooler, sofa
  K.box(2.6, 0.9, 0.6, 0x8a8f96, -hw + 2.2, 0, D - 0.5); K.box(0.4, 0.5, 0.35, 0x222222, -hw + 1.4, 0.9, D - 0.5, { solid: false }); K.cyl(0.18, 1.2, 0x9ec9e6, -hw + 3.4, 0, D - 0.5, { solid: true });
  K.box(2.4, 0.42, 0.9, brand, -hw + 2.2, 0, D - 3.0); K.spots.coffee = new THREE.Vector3(-hw + 1.6, 0, D - 1.4);
  for (let i = 0; i < 4; i++) K.box(5.6, 0.04, 0.5, 0xffffff, -hw + 5 + (i % 2) * 12, H - 0.04, 4 + (i >> 1) * 6, { solid: false });
  for (const [x, z] of [[-4, 6], [8, 6], [-4, 12], [6, 12], [-hw + 4, 8]]) K.lights.push([x, 3.0, z, 0xffffff, 9]);
  for (const [x, z] of [[hw - 0.6, 1.2], [-hw + 0.7, 8], [hw - 0.6, 8]]) { K.box(0.5, 0.6, 0.5, 0xf2f2f2, x, 0, z); K.cyl(0.2, 0.9, 0x3d7a3a, x, 0.6, z, { r2: 0.32 }); }
  if (co === 'unf') {       // Avir's creator studio: ring light, camera on a tripod, green screen, neon sign
    K.box(4, 2.8, 0.05, 0x22b14c, -hw + 4.5, 0, 9.6, { solid: false }); K.cyl(0.03, 1.5, 0x222222, -hw + 4.5, 0, 6.4); K.box(0.25, 0.16, 0.3, 0x111111, -hw + 4.5, 1.5, 6.4, { solid: false });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.04, 8, 32), new THREE.MeshBasicMaterial({ color: 0xffffff })); ring.position.set(-hw + 3.4, 1.6, 7.0); K.extra.push(ring);
    K.lights.push([-hw + 3.4, 1.8, 7.4, 0xffffff, 10]); K.spots.studio = new THREE.Vector3(-hw + 4.5, 0, 8.6);
  }
  const ppl = [[-hw + 4.5, 2.6, Math.PI, 'reception'], [-hw + 9.6, 5.6, 0.3, 'staff'], [-hw + 13.4, 8.8, 2.6, 'staff'], [hw - 3.2, 11.0, Math.PI, 'boss'], [-hw + 2.8, D - 1.6, 0.8, 'staff'], [-hw + 16.6, 5.8, -0.6, 'staff']];
  ppl.forEach(([x, z, yaw, line], i) => K.person(null, [3, 14, 0, 6, 13, 5][i] + (seed % 2), x, z, yaw, line));
  return { door: new THREE.Vector3(-hw + 2.5, 0, 0.75), out: 'front', W, D, name };
}

export class Interiors {
  constructor(scene, statics) { this.scene = scene; this.statics = statics; this.cur = null; }
  enter(kind, seed, opts = {}) {
    this.exit(true);
    const g = new THREE.Group(); g.position.copy(BASE); const K = new Kit();
    const info = kind === 'office' ? office(K, seed, opts.co) : home(K, seed, kind === 'flat');
    const collider = K.build(g, this.statics); this.scene.add(g);
    if (K.fan) { const f = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.03, 0.16), new THREE.MeshStandardMaterial({ color: 0x8a7a66 })); const f2 = f.clone(); f2.rotation.y = Math.PI / 2; const fg = new THREE.Group(); fg.add(f, f2);
      fg.position.set(-info.W / 2 + 2.6, 3.1 - 0.55, 2.2); g.add(fg); this.fan = fg; } else this.fan = null;
    const toWorld = (v) => v.clone().add(BASE);
    this.cur = { kind, seed, opts, g, collider, info, K, door: toWorld(info.door), seats: K.seats.map((s) => ({ ...s, p: toWorld(s.p) })),
      spots: Object.fromEntries(Object.entries(K.spots).map(([k, v]) => [k, toWorld(v)])), lights: K.lights.map(([x, y, z, c, i]) => [toWorld(new THREE.Vector3(x, y, z)), c, i]),
      people: K.people.map((p) => ({ ...p, w: toWorld(new THREE.Vector3(p.x, 0, p.z)) })), tv: K.tv, views: K.views || [] };
    return this.cur;
  }
  exit(silent) { if (!this.cur) return; this.scene.remove(this.cur.g); this.cur.g.traverse((o) => { if (o.isMesh && o.geometry && !this.statics.some((s) => s.geometry === o.geometry)) o.geometry.dispose(); }); this.cur = null; }
  update(dt, time) { if (!this.cur) return; if (this.fan) this.fan.rotation.y += dt * 9; this.cur.tv?.map.userData.tick?.(time); }
}

// door markers on the outside of buildings, from the world's own building meshes
export function findDoors(buildings, collider) {
  const doors = []; const ray = new THREE.Raycaster(); ray.firstHitOnly = true; const down = new THREE.Vector3(0, -1, 0);
  const ok = (p) => { ray.set(new THREE.Vector3(p.x, p.y + 2.4, p.z), down); ray.far = 4.5; const h = ray.intersectObject(collider)[0]; return h && h.point.y < p.y + 1.2 && h.point.y > p.y - 1.5 ? h.point.y : null; };
  for (const b of buildings) {
    const c = b.box.getCenter(new THREE.Vector3()), s = b.box.getSize(new THREE.Vector3()); const y0 = b.box.min.y;
    const faces = b.face ? [b.face] : ['+z', '-z'];
    for (const f of faces) {
      const sg = f[0] === '+' ? 1 : -1; const p = new THREE.Vector3(b.doorX ?? c.x, y0, c.z + sg * (s.z / 2 + 0.7)); const gy = ok(p);
      if (gy !== null) { p.y = gy; doors.push({ p, kind: b.kind, seed: b.seed, name: b.name, out: new THREE.Vector3(0, 0, sg) }); break; }
    }
  }
  return doors;
}

// v13 "Marine Drive" sea-face: a self-contained walkable promenade far from the city (its own ground + BVH collider,
// like an interior but open-air). A curved kerb + railing, an animated sea, a hazy skyline across the bay, palms,
// benches and lamps. Reached from the TRAVEL menu; walking to the arch (or the menu) returns to the villa.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshBVH } from 'three-mesh-bvh';

export const SEA_BASE = new THREE.Vector3(-850, 0, -300);   // far west of the city, inside the sky dome
const R = (() => { let s = 91; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();

export class SeaFace {
  constructor(scene) {
    this.scene = scene; this.built = false; this.group = new THREE.Group(); this.group.visible = false; scene.add(this.group);
    this.spawn = SEA_BASE.clone().add(new THREE.Vector3(0, 0.6, 2)); this.exit = SEA_BASE.clone().add(new THREE.Vector3(0, 0, 13.5));
  }
  build() {
    if (this.built) return; this.built = true; const B = SEA_BASE; const g = this.group;
    const vc = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82 });
    const parts = []; const push = (geo, col, x, y, z, ry = 0) => { const q = geo.index ? geo.toNonIndexed() : geo; const n = q.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(col); for (let i = 0; i < n; i++) { a[i * 3] = k.r; a[i * 3 + 1] = k.g; a[i * 3 + 2] = k.b; } q.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (ry) q.rotateY(ry); q.translate(B.x + x, B.y + y, B.z + z); parts.push(q); };
    const col = []; const pushCol = (geo, x, y, z, ry = 0) => { const q = geo.index ? geo.toNonIndexed() : geo; if (ry) q.rotateY(ry); q.translate(B.x + x, B.y + y, B.z + z); col.push(q); };
    // promenade deck (paved) + a lower road behind it, over a length L along x
    const L = 150, wPromenade = 14, wRoad = 12;
    const deck = new THREE.BoxGeometry(L, 0.3, wPromenade); push(deck, 0xc9b89a, 0, 0.0, 0); pushCol(new THREE.BoxGeometry(L, 0.3, wPromenade), 0, 0.0, 0);
    const road = new THREE.BoxGeometry(L, 0.26, wRoad); push(road, 0x2a2a2d, 0, -0.02, wPromenade / 2 + wRoad / 2); pushCol(new THREE.BoxGeometry(L, 0.26, wRoad), 0, -0.02, wPromenade / 2 + wRoad / 2);
    // sea-side kerb wall (where people sit / lean) along the water edge
    const kerbZ = -wPromenade / 2 - 0.4; push(new THREE.BoxGeometry(L, 0.9, 0.8), 0xbfb79f, 0, 0.45, kerbZ); pushCol(new THREE.BoxGeometry(L, 0.9, 0.8), 0, 0.45, kerbZ);
    // tetrapods along the waterline
    for (let x = -L / 2 + 4; x < L / 2; x += 6) { const t = new THREE.DodecahedronGeometry(0.9, 0); push(t, 0x8d8477, x + (R() - 0.5) * 2, 0.2, kerbZ - 1.6 - R(), R() * 6); }
    // railing posts + rail
    for (let x = -L / 2 + 2; x < L / 2; x += 3) { push(new THREE.CylinderGeometry(0.06, 0.06, 1.0, 8), 0x3a4047, x, 1.1, kerbZ - 0.1); }
    push(new THREE.BoxGeometry(L, 0.1, 0.1), 0x4a515a, 0, 1.55, kerbZ - 0.1); push(new THREE.BoxGeometry(L, 0.07, 0.07), 0x4a515a, 0, 1.2, kerbZ - 0.1);
    // the sea: a big animated plane sloping to the horizon
    const seaGeo = new THREE.PlaneGeometry(900, 700, 1, 1); seaGeo.rotateX(-Math.PI / 2); seaGeo.translate(B.x, B.y - 0.2, B.z + kerbZ - 350);
    const seaMat = new THREE.MeshStandardMaterial({ color: 0x184a6e, roughness: 0.46, metalness: 0.15, envMapIntensity: 0.4 });
    seaMat.onBeforeCompile = (sh) => { sh.uniforms.uT = this.uT = { value: 0 }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed.y += sin(position.x*0.08+uT)*0.12 + sin(position.z*0.11+uT*1.3)*0.1;'); };
    this.sea = new THREE.Mesh(seaGeo, seaMat); this.sea.renderOrder = -1; g.add(this.sea);
    // hazy skyline of towers across the bay (behind the sea)
    const sky = []; for (let i = 0; i < 70; i++) { const h = 8 + R() * 46, w = 5 + R() * 9; const bx = -220 + i * 6.2 + R() * 3; const bz = kerbZ - 120 - R() * 70; const c = new THREE.Color().setHSL(0.09 + R() * 0.04, 0.12, 0.55 + R() * 0.15); const geo = new THREE.BoxGeometry(w, h, w); const q = geo.toNonIndexed(); const n = q.attributes.position.count, a = new Float32Array(n * 3); for (let k = 0; k < n; k++) { a[k * 3] = c.r; a[k * 3 + 1] = c.g; a[k * 3 + 2] = c.b; } q.setAttribute('color', new THREE.BufferAttribute(a, 3)); q.translate(B.x + bx, B.y + h / 2 - 1, B.z + bz); parts.push(q); }
    // palms along the promenade
    for (let x = -L / 2 + 6; x < L / 2; x += 11) { const px = x + (R() - 0.5) * 2, pz = 1.5; push(new THREE.CylinderGeometry(0.16, 0.22, 4.2, 7), 0x7a5a36, px, 2.1, pz); pushCol(new THREE.CylinderGeometry(0.3, 0.3, 4.2, 6), px, 2.1, pz);
      for (let f = 0; f < 6; f++) { const fr = new THREE.BoxGeometry(2.6, 0.08, 0.5); push(fr, 0x2f6e35, px + Math.cos(f / 6 * 6.28) * 1.2, 4.1, pz + Math.sin(f / 6 * 6.28) * 1.2, f / 6 * 6.28); } }
    // benches facing the sea + lamp posts
    for (let x = -L / 2 + 10; x < L / 2; x += 16) { push(new THREE.BoxGeometry(1.8, 0.1, 0.5), 0x6b4a2c, x, 0.65, -1.5); push(new THREE.BoxGeometry(1.8, 0.5, 0.1), 0x6b4a2c, x, 0.9, -1.75);
      push(new THREE.CylinderGeometry(0.08, 0.1, 3.4, 8), 0x33383f, x + 6, 1.9, 2.4); const lamp = new THREE.SphereGeometry(0.22, 10, 8); push(lamp, 0xfff1c8, x + 6, 3.6, 2.4); }
    // an exit arch back to the city, straddling the road behind the promenade
    push(new THREE.BoxGeometry(1.0, 4.2, 1.0), 0x8a3b2b, -3.5, 2.1, 13.5); push(new THREE.BoxGeometry(1.0, 4.2, 1.0), 0x8a3b2b, 3.5, 2.1, 13.5); push(new THREE.BoxGeometry(8.5, 1.1, 1.0), 0x9a4535, 0, 4.2, 13.5);
    pushCol(new THREE.BoxGeometry(1, 4.2, 1), -3.5, 2.1, 13.5); pushCol(new THREE.BoxGeometry(1, 4.2, 1), 3.5, 2.1, 13.5);
    const mesh = new THREE.Mesh(mergeGeometries(parts), vc); mesh.castShadow = true; mesh.receiveShadow = true; g.add(mesh);
    // sign on the arch
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const cx = cv.getContext('2d'); cx.fillStyle = '#10243a'; cx.fillRect(0, 0, 512, 128); cx.fillStyle = '#ffd36b'; cx.font = 'bold 54px system-ui'; cx.textAlign = 'center'; cx.fillText('🌊 AVIR SEA-FACE', 256, 58); cx.font = '28px system-ui'; cx.fillStyle = '#cfe3f5'; cx.fillText('Marine Drive · Walk to the arch to go back', 256, 98);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; const sign = new THREE.Mesh(new THREE.PlaneGeometry(7, 1.75), new THREE.MeshBasicMaterial({ map: tex })); sign.position.set(B.x, B.y + 4.2, B.z + 13.0); sign.rotation.y = Math.PI; g.add(sign);
    // collider
    const colGeo = mergeGeometries(col, false); colGeo.boundsTree = new MeshBVH(colGeo, { maxLeafTris: 10 }); this.collider = new THREE.Mesh(colGeo, new THREE.MeshBasicMaterial({ visible: false })); this.collider.name = 'seacollider'; g.add(this.collider);
  }
  update(dt) { if (this.group.visible && this.uT) this.uT.value += dt; }
}

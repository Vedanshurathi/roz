// v13 cinematic micro-actions: a chai hand-over + drink, cooking at the hob (pan, flame, steam, stirring) and the
// RozBazaar delivery hand-over. Props are small procedural meshes parented to Avir's right-hand bone; a tiny timeline
// runner holds Avir in a chosen clip (player.mode = 'pose') and animates the props, then hands control back.
import * as THREE from 'three';

const M = (c, r = 0.6, m = 0, e = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, emissive: e, emissiveIntensity: e ? 1 : 0 });

export function makeChaiCup() {       // a cutting-chai glass with tea in it
  const g = new THREE.Group();
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.024, 0.075, 16), new THREE.MeshStandardMaterial({ color: 0xdfe6ea, roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.5 }));
  const tea = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.023, 0.05, 16), M(0x9c6b3b, 0.3)); tea.position.y = -0.008; tea.name = 'tea';
  g.add(glass, tea); g.scale.setScalar(1.7); return g;
}
export function makeBag() {            // a RozBazaar veg bag (green cloth, with a sabzi top)
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.2, 0.1), M(0x2f9e52, 0.8)); body.castShadow = true;
  const veg = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), M(0xd23b2b, 0.6)); veg.position.set(0.03, 0.12, 0); veg.scale.set(1, 0.7, 1);
  const veg2 = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), M(0x3f9e35, 0.6)); veg2.position.set(-0.03, 0.11, 0.02);
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.05), M(0xffffff, 0.5)); logo.position.set(0, 0.02, 0.051);
  g.add(body, veg, veg2, logo); return g;
}
export function makeLadle() {
  const g = new THREE.Group();
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.26, 8), M(0x3a3a3a, 0.5, 0.4)); handle.rotation.z = Math.PI / 2;
  const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8, 0, Math.PI * 2, 0, Math.PI / 2), M(0x9a9a9a, 0.4, 0.6)); bowl.position.set(0.15, -0.02, 0); bowl.rotation.x = Math.PI;
  g.add(handle, bowl); return g;
}

export class Actions {
  constructor(scene, player, camera) {
    this.scene = scene; this.player = player; this.camera = camera;
    this.hand = player.model.getObjectByName('RightHand') || player.model.getObjectByName('mixamorigRightHand');
    this.held = null; this.seq = null; this.extra = []; this.toast = null; this.timed = [];
  }
  // attach a prop to Avir's hand for a fixed time (used for the delivery bag hand-over, independent of a full sequence)
  holdProp(prop, dur = 2.4, pos = [0.02, 0.01, 0.05], rot = [0, 0, 0]) {
    if (!this.hand) return; prop.position.set(...pos); prop.rotation.set(...rot); this.hand.add(prop); this.timed.push({ prop, t: dur });
  }
  grab(prop, pos = [0.02, 0.01, 0.03], rot = [0, 0, 0], scl = 1) {
    this.drop(); if (!this.hand) return; prop.position.set(...pos); prop.rotation.set(...rot); prop.scale.setScalar(scl);
    this.hand.add(prop); this.held = prop;
  }
  drop() { if (this.held) { this.held.parent?.remove(this.held); this.held = null; } }
  // run a timeline: {dur, clip, face, steps:[{t,fn}], tick:(t,dt)=>{}, done:fn}
  run(seq) {
    this.cancel(); this.seq = { ...seq, t: 0, i: 0 }; const pl = this.player;
    pl.mode = 'pose'; pl.poseClip = seq.clip || 'Idle'; if (seq.face !== undefined) pl.face = seq.face;
    pl.lockAction = true;
  }
  cancel() { if (!this.seq) return; this.seq = null; this.drop(); for (const e of this.extra) e.parent?.remove(e); this.extra = []; this.player.lockAction = false; if (this.player.mode === 'pose') this.player.mode = 'walk'; }
  addExtra(obj) { this.scene.add(obj); this.extra.push(obj); return obj; }
  update(dt) {
    for (let i = this.timed.length - 1; i >= 0; i--) { const e = this.timed[i]; e.t -= dt; if (e.t <= 0) { e.prop.parent?.remove(e.prop); this.timed.splice(i, 1); } }
    const s = this.seq; if (!s) return; const t0 = s.t; s.t += dt;
    if (s.clipAt) for (const [at, clip] of s.clipAt) if (t0 < at && s.t >= at) this.player.poseClip = clip;
    if (s.steps) for (; s.i < s.steps.length; s.i++) { if (s.steps[s.i].t > s.t) break; try { s.steps[s.i].fn(this); } catch (e) {} }
    if (s.tick) try { s.tick(s.t, dt, this); } catch (e) {}
    if (s.t >= s.dur) { const d = s.done; this.cancel(); if (d) try { d(); } catch (e) {} }
  }
  get busy() { return !!this.seq; }
}

// a sizzling pan with flame + rising steam, placed in the world (not the hand) for cooking
export function makePan(scene) {
  const g = new THREE.Group();
  const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.14, 0.05, 20), M(0x2b2b2b, 0.5, 0.5)); pan.castShadow = true;
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.22, 8), M(0x111111, 0.6)); handle.rotation.z = Math.PI / 2; handle.position.x = 0.26;
  const food = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.12, 0.03, 18), M(0xc66a28, 0.7)); food.position.y = 0.03; food.name = 'food';
  const flame = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.12, 14), new THREE.MeshBasicMaterial({ color: 0x3aa0ff, transparent: true, opacity: 0.7 })); flame.position.y = -0.09; flame.name = 'flame';
  const light = new THREE.PointLight(0xffa64a, 0.0, 3, 2); light.position.y = 0.2; light.name = 'glow';
  g.add(pan, handle, food, flame, light);
  // steam: a few soft sprites rising
  const steam = []; const tex = steamTex();
  for (let i = 0; i < 6; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false, color: 0xf2f2f2 })); sp.scale.setScalar(0.18); g.add(sp); steam.push(sp); }
  g.userData.steam = steam; g.userData.flame = flame; g.userData.light = light; g.userData.food = food;
  return g;
}
function steamTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const gr = x.createRadialGradient(32, 32, 2, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); return t;
}
export function tickPan(pan, t, dt) {
  const fl = pan.userData.flame, li = pan.userData.light; if (fl) { fl.scale.y = 1 + 0.25 * Math.sin(t * 22); fl.material.opacity = 0.55 + 0.2 * Math.sin(t * 17); } if (li) li.intensity = 1.6 + 0.5 * Math.sin(t * 15);
  const st = pan.userData.steam; if (st) st.forEach((sp, k) => { const ph = (t * 0.5 + k / st.length) % 1; sp.position.set(0.04 * Math.sin((k + t) * 2), 0.1 + ph * 0.6, 0.03 * Math.cos(k + t)); sp.material.opacity = 0.5 * (1 - ph); sp.scale.setScalar(0.12 + ph * 0.22); });
}

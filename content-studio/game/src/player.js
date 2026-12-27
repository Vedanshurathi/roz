// Avir: animated third-person character with a capsule collider against the world BVH (method of the three-mesh-bvh
// character example). Modes: 'walk' (normal), 'train' (walking inside a moving train, in train coordinates), 'sit'
// (bench), 'car' (driving; Avir hidden). Input: keyboard + mouse (drag or pointer-lock look) and a phone layout with a
// floating joystick under the left thumb, swipe-to-look on the right, auto-follow camera, big context buttons.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const R = 0.32, H = 1.72, GRAV = -24, WALK = 2.2, RUN = 6.0, JUMP = 7.2;
export class Player {
  constructor(scene, camera, collider) {
    this.scene = scene; this.camera = camera; this.collider = collider; this.mode = 'walk';
    this.root = new THREE.Group(); scene.add(this.root);
    this.seg = new THREE.Line3(new THREE.Vector3(0, H - R, 0), new THREE.Vector3(0, R, 0));
    this.vel = new THREE.Vector3(); this.onGround = false; this.yaw = 0; this.pitch = 0.2; this.dist = 4.2; this.face = 0;
    this.keys = {}; this.joy = new THREE.Vector2(); this.runToggle = false; this.jumpReq = false; this.actReq = false; this.pedal = { gas: 0, brake: 0 };
    this.lastLook = 0; this.camHits = [];
    this.tmp = { v: new THREE.Vector3(), v2: new THREE.Vector3(), box: new THREE.Box3(), mat: new THREE.Matrix4(), seg: new THREE.Line3() };
    this.ray = new THREE.Raycaster(); this.ray.firstHitOnly = true;
  }
  async load(url) {
    const g = await new GLTFLoader().loadAsync(url); this.model = g.scene; this.root.add(this.model);
    this.model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; if (o.material) o.material.envMapIntensity = 0.8; } });
    this.mixer = new THREE.AnimationMixer(this.model); this.actions = {};
    for (const c of g.animations) this.actions[c.name] = this.mixer.clipAction(c);
    this.cur = null; this.play('Idle');
  }
  play(name, fade = 0.22) {
    const a = this.actions[name]; if (!a || this.cur === a) return;
    a.reset().setEffectiveWeight(1).fadeIn(fade).play(); if (this.cur) this.cur.fadeOut(fade); this.cur = a;
  }
  teleport(p) { this.root.position.copy(p); this.vel.set(0, 0, 0); }
  // ---------------- input
  bindInput(dom, touch) {
    addEventListener('keydown', (e) => { this.keys[e.code] = true; if (e.code === 'Space') this.jumpReq = true; if (e.code === 'KeyE' || e.code === 'KeyF') this.actReq = true; });
    addEventListener('keyup', (e) => { this.keys[e.code] = false; });
    // mouse: drag to look; click locks the pointer on laptops (Esc releases)
    let drag = null;
    dom.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; });
    addEventListener('pointermove', (e) => {
      if (document.pointerLockElement === dom) { this.look(e.movementX, e.movementY, 0.0026); return; }
      if (drag && e.pointerId === drag.id) { this.look(e.clientX - drag.x, e.clientY - drag.y, 0.006); drag.x = e.clientX; drag.y = e.clientY; }
    });
    addEventListener('pointerup', (e) => { if (drag && e.pointerId === drag.id) drag = null; });
    dom.addEventListener('dblclick', () => { if (!touch) { try { dom.requestPointerLock?.(); } catch { /* refused */ } } });
    dom.addEventListener('wheel', (e) => { this.dist = THREE.MathUtils.clamp(this.dist + e.deltaY * 0.004, 1.8, 14); }, { passive: true });
    if (!touch) return;
    // phone: floating joystick on the left 45%, swipe-look on the rest
    const pad = document.getElementById('pad'), base = document.getElementById('jbase'), knob = document.getElementById('jknob');
    const tp = new Map();
    pad.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      if (e.clientX < innerWidth * 0.45 && ![...tp.values()].some((t) => t.kind === 'joy')) {
        tp.set(e.pointerId, { kind: 'joy', x0: e.clientX, y0: e.clientY }); base.style.display = 'block';
        base.style.left = `${e.clientX - 60}px`; base.style.top = `${e.clientY - 60}px`; knob.style.transform = '';
      } else tp.set(e.pointerId, { kind: 'look', x: e.clientX, y: e.clientY });
      pad.setPointerCapture(e.pointerId); e.preventDefault();
    });
    pad.addEventListener('pointermove', (e) => {
      const t = tp.get(e.pointerId); if (!t) return;
      if (t.kind === 'joy') { let dx = e.clientX - t.x0, dy = e.clientY - t.y0; const l = Math.hypot(dx, dy), m = 55; if (l > m) { dx *= m / l; dy *= m / l; }
        this.joy.set(dx / m, dy / m); knob.style.transform = `translate(${dx}px,${dy}px)`; }
      else { this.look(e.clientX - t.x, e.clientY - t.y, 0.0075); t.x = e.clientX; t.y = e.clientY; }
    });
    const end = (e) => { const t = tp.get(e.pointerId); if (!t) return; tp.delete(e.pointerId); if (t.kind === 'joy') { this.joy.set(0, 0); base.style.display = 'none'; } };
    pad.addEventListener('pointerup', end); pad.addEventListener('pointercancel', end);
    const hold = (id, on, off) => { const b = document.getElementById(id); b.addEventListener('pointerdown', (e) => { on(); b.classList.add('on'); e.stopPropagation(); e.preventDefault(); });
      for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(ev, () => { off(); b.classList.remove('on'); }); };
    hold('bjump', () => { this.jumpReq = true; }, () => {});
    hold('bgas', () => { this.pedal.gas = 1; }, () => { this.pedal.gas = 0; }); hold('bbrake', () => { this.pedal.brake = 1; }, () => { this.pedal.brake = 0; });
    document.getElementById('bact').addEventListener('pointerdown', (e) => { this.actReq = true; e.stopPropagation(); e.preventDefault(); });
    const br = document.getElementById('brun'); br.addEventListener('pointerdown', (e) => { this.runToggle = !this.runToggle; br.classList.toggle('on', this.runToggle); e.stopPropagation(); e.preventDefault(); });
  }
  look(dx, dy, k) { this.yaw -= dx * k; this.pitch = THREE.MathUtils.clamp(this.pitch + dy * k * 0.7, this.fp || this.mode === 'cab' ? -0.9 : -0.35, this.fp || this.mode === 'cab' ? 0.9 : 1.2); this.lastLook = performance.now(); }
  input() {
    const k = this.keys; let ix = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), iz = (k.KeyS || k.ArrowDown ? 1 : 0) - (k.KeyW || k.ArrowUp ? 1 : 0);
    if (this.joy.lengthSq() > 0.01) { ix = this.joy.x; iz = this.joy.y; }
    return { ix, iz, mag: Math.min(1, Math.hypot(ix, iz)), run: k.ShiftLeft || k.ShiftRight || this.runToggle };
  }
  carInput() {
    const k = this.keys; const { ix, iz } = this.input();
    let throttle = -iz; if (this.pedal.gas) throttle = 1; if (this.pedal.brake) throttle = -1;
    if (this.joy.lengthSq() > 0.01 && !this.pedal.gas && !this.pedal.brake) throttle = Math.max(-1, Math.min(1, -this.joy.y * 1.2));
    return { throttle, steer: -ix, handbrake: !!k.Space };
  }
  // ---------------- update
  update(dt, ctx = {}) {
    if (this.mode === 'cab') { this.model.visible = false; this.fpCamera(dt); return; }
    if (this.mode === 'car') {
      if (this.bike) { this.model.visible = !this.fp; this.mixer.update(dt); this.play('Ride'); this.model.position.set(0, this.bikeDrop ?? -0.2, 0); this.model.rotation.set(0, this.face, 0); this.model.rotateZ(this.lean || 0); }
      else this.model.visible = false;
      return;
    }
    this.model.visible = true;
    if (this.mode === 'pose') { this.mixer.update(dt); this.play(this.poseClip || 'Idle'); this.model.position.set(0, 0, 0); this.model.rotation.y = this.face; this.updateCamera(dt, ctx.camTargets); return; }
    if (this.mode === 'passenger') { this.mixer.update(dt); this.play('SitIdle'); this.model.position.set(0, -0.47, 0); this.model.rotation.y = this.face; this.updateCamera(dt, ctx.camTargets); return; }
    if (this.mode === 'sit') { this.mixer.update(dt); this.play('SitIdle'); this.model.position.set(-Math.sin(this.face) * (this.sitBack ?? 0.06), this.sitDrop ?? -0.47, -Math.cos(this.face) * (this.sitBack ?? 0.06)); this.model.rotation.y = this.face; this.updateCamera(dt, ctx.camTargets); return; }
    this.model.position.set(0, 0, 0);
    const { ix, iz, mag, run } = this.input(); const running = run && mag > 0.1;
    const speed = (running ? RUN : WALK) * mag;
    const fwd = new THREE.Vector3(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)), right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const move = new THREE.Vector3().addScaledVector(right, ix).addScaledVector(fwd, -iz); if (move.lengthSq() > 0) move.normalize();
    if (this.mode === 'train') { ctx.trainMove?.(move, speed, dt); this.onGround = true; this.vel.set(0, 0, 0); }
    else {
      if (this.jumpReq && this.onGround) { this.vel.y = JUMP; this.onGround = false; }
      const steps = 5, h = dt / steps;
      for (let s = 0; s < steps; s++) {
        this.vel.y += this.onGround ? 0 : GRAV * h;
        this.root.position.addScaledVector(this.vel, h); this.root.position.addScaledVector(move, speed * h);
        this.collide(h);
      }
      if (this.root.position.y < -60) this.teleport(this.spawn.clone());
    }
    this.jumpReq = false;
    if (move.lengthSq() > 0) { const target = Math.atan2(move.x, move.z); let d = target - this.face; d = Math.atan2(Math.sin(d), Math.cos(d)); this.face += d * Math.min(1, dt * 12);
      // phone: the camera swings round behind Avir while he runs and you are not swiping
      if (ctx.autoFollow && performance.now() - this.lastLook > 1200 && mag > 0.3) { let dy = (this.face + Math.PI) - this.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.yaw += dy * Math.min(1, dt * 1.6 * mag); } }
    this.model.rotation.y = this.face; this.mixer.update(dt);
    this.play(!this.onGround && this.vel.y > -2 || this.airTime > 0.25 ? 'Air' : speed > 4 ? 'Run' : speed > 0.2 ? 'Walk' : 'Idle');
    if (this.actions.Walk) this.actions.Walk.timeScale = Math.max(0.6, speed / WALK);
    this.airTime = this.onGround ? 0 : (this.airTime || 0) + dt;
    this.updateCamera(dt, ctx.camTargets);
  }
  collide(h) {
    const { v, v2, box, mat, seg } = this.tmp; const c = this.collider; this.root.updateMatrixWorld();
    mat.copy(c.matrixWorld).invert(); seg.copy(this.seg); seg.start.applyMatrix4(this.root.matrixWorld).applyMatrix4(mat); seg.end.applyMatrix4(this.root.matrixWorld).applyMatrix4(mat);
    box.makeEmpty(); box.expandByPoint(seg.start); box.expandByPoint(seg.end); box.min.addScalar(-R); box.max.addScalar(R);
    c.geometry.boundsTree.shapecast({
      intersectsBounds: (b) => b.intersectsBox(box),
      intersectsTriangle: (tri) => { const tp = v, cp = v2; const d = tri.closestPointToSegment(seg, tp, cp);
        if (d < R) { const depth = R - d; const dir = cp.sub(tp).normalize(); seg.start.addScaledVector(dir, depth); seg.end.addScaledVector(dir, depth); } },
    });
    const np = v.copy(seg.end).applyMatrix4(c.matrixWorld); const dv = v2.subVectors(np, this.root.position.clone().add(this.seg.end));
    this.onGround = dv.y > Math.abs(h * this.vel.y * 0.25);
    const off = Math.max(0, dv.length() - 1e-5); dv.normalize().multiplyScalar(off); this.root.position.add(dv);
    if (!this.onGround) { dv.normalize(); this.vel.addScaledVector(dv, -dv.dot(this.vel)); } else this.vel.set(0, 0, 0);
  }
  fpCamera(dt) {         // first person: eyes at head height, looking where the camera yaw/pitch points
    const head = this.root.position.clone().add(new THREE.Vector3(0, this.mode === 'sit' || this.mode === 'passenger' ? 1.2 : this.mode === 'cab' ? 1.62 : 1.62, 0));
    const dir = new THREE.Vector3(Math.sin(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), Math.cos(this.yaw) * Math.cos(this.pitch));
    this.camera.position.copy(head).addScaledVector(dir, -0.18); this.camera.lookAt(head.clone().addScaledVector(dir, -2));
  }
  updateCamera(dt, extra) {
    if (this.fp) { this.model.visible = false; this.fpCamera(dt); return; }
    const head = this.root.position.clone().add(new THREE.Vector3(0, (this.mode === 'sit' || this.mode === 'passenger') ? 1.15 : 1.55, 0));
    const dir = new THREE.Vector3(Math.sin(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), Math.cos(this.yaw) * Math.cos(this.pitch));
    let d = this.mode === 'train' ? Math.min(this.dist, 2.5) : this.mode === 'sit' ? Math.min(this.dist, 3.4) : this.mode === 'pose' ? Math.min(this.dist, 3.0) : this.dist; this.ray.set(head, dir); this.ray.far = d;
    const objs = this.mode === 'train' ? (extra || []) : [this.collider, ...(extra || [])];
    const hit = this.ray.intersectObjects(objs, true)[0]; if (hit) d = Math.max(0.5, hit.distance - 0.25);
    this.camDist = this.camDist === undefined ? d : THREE.MathUtils.lerp(this.camDist, d, Math.min(1, dt * (d < this.camDist ? 18 : 4)));
    this.camera.position.copy(head).addScaledVector(dir, this.camDist); this.camera.lookAt(head);
  }
}

// Avir: animated third-person character with a capsule collider against the world BVH (method of the three-mesh-bvh
// character example), orbit camera that pulls in when walls are in the way, keyboard / mouse / touch input.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const R = 0.32, H = 1.72, GRAV = -24, WALK = 2.2, RUN = 6.0, JUMP = 7.2;
export class Player {
  constructor(scene, camera, collider) {
    this.scene = scene; this.camera = camera; this.collider = collider;
    this.root = new THREE.Group(); scene.add(this.root);
    this.seg = new THREE.Line3(new THREE.Vector3(0, H - R, 0), new THREE.Vector3(0, R, 0));
    this.vel = new THREE.Vector3(); this.onGround = false; this.yaw = 0; this.pitch = 0.18; this.dist = 4.2; this.face = 0;
    this.keys = {}; this.joy = new THREE.Vector2(); this.runToggle = false; this.jumpReq = false;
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
  bindInput(dom) {
    addEventListener('keydown', (e) => { this.keys[e.code] = true; if (e.code === 'Space') this.jumpReq = true; if (e.code === 'KeyE') this.actReq = true; });
    addEventListener('keyup', (e) => { this.keys[e.code] = false; });
    let drag = null;
    dom.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' || e.clientX > innerWidth * 0.4) drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; });
    addEventListener('pointermove', (e) => { if (!drag || e.pointerId !== drag.id) return;
      this.yaw -= (e.clientX - drag.x) * 0.006; this.pitch = THREE.MathUtils.clamp(this.pitch + (e.clientY - drag.y) * 0.004, -0.35, 1.2); drag.x = e.clientX; drag.y = e.clientY; });
    addEventListener('pointerup', (e) => { if (drag && e.pointerId === drag.id) drag = null; });
    dom.addEventListener('wheel', (e) => { this.dist = THREE.MathUtils.clamp(this.dist + e.deltaY * 0.004, 1.8, 14); }, { passive: true });
    // touch joystick
    const joy = document.getElementById('joy'), knob = joy.querySelector('i'); let jid = null, jc = null;
    joy.addEventListener('pointerdown', (e) => { jid = e.pointerId; const r = joy.getBoundingClientRect(); jc = { x: r.left + r.width / 2, y: r.top + r.height / 2 }; joy.setPointerCapture(jid); e.stopPropagation(); });
    joy.addEventListener('pointermove', (e) => { if (e.pointerId !== jid) return; const dx = e.clientX - jc.x, dy = e.clientY - jc.y; const l = Math.min(1, Math.hypot(dx, dy) / 60);
      const a = Math.atan2(dy, dx); this.joy.set(Math.cos(a) * l, Math.sin(a) * l); knob.style.transform = `translate(${this.joy.x * 45}px,${this.joy.y * 45}px)`; });
    const jend = (e) => { if (e.pointerId !== jid) return; jid = null; this.joy.set(0, 0); knob.style.transform = ''; };
    joy.addEventListener('pointerup', jend); joy.addEventListener('pointercancel', jend);
    document.getElementById('bact').addEventListener('pointerdown', (e) => { this.actReq = true; e.stopPropagation(); });
    document.getElementById('bjump').addEventListener('pointerdown', (e) => { this.jumpReq = true; e.stopPropagation(); });
    const br = document.getElementById('brun'); br.addEventListener('pointerdown', (e) => { this.runToggle = !this.runToggle; br.classList.toggle('on', this.runToggle); e.stopPropagation(); });
  }
  update(dt) {
    if (this.riding) {          // standing in the train: the train carries him, he faces out of the doorway
      if (this.model) { this.model.rotation.y = this.rideFace ?? this.face; this.mixer.update(dt); this.play('Idle'); }
      this.vel.set(0, 0, 0); this.onGround = true; this.updateCamera(dt, true); return;
    }
    const k = this.keys; let ix = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), iz = (k.KeyS || k.ArrowDown ? 1 : 0) - (k.KeyW || k.ArrowUp ? 1 : 0);
    if (this.joy.lengthSq() > 0.01) { ix = this.joy.x; iz = this.joy.y; }
    const mag = Math.min(1, Math.hypot(ix, iz)); const running = (k.ShiftLeft || k.ShiftRight || this.runToggle) && mag > 0.1;
    const speed = (running ? RUN : WALK) * mag;
    const fwd = new THREE.Vector3(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)), right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const move = new THREE.Vector3().addScaledVector(right, ix).addScaledVector(fwd, -iz); if (move.lengthSq() > 0) move.normalize();
    if (this.jumpReq && this.onGround) { this.vel.y = JUMP; this.onGround = false; }
    this.jumpReq = false;
    const steps = 5, h = dt / steps;
    for (let s = 0; s < steps; s++) {
      this.vel.y += this.onGround ? 0 : GRAV * h;
      this.root.position.addScaledVector(this.vel, h); this.root.position.addScaledVector(move, speed * h);
      this.collide(h);
    }
    if (this.root.position.y < -60) this.teleport(this.spawn.clone());
    if (move.lengthSq() > 0) { const target = Math.atan2(move.x, move.z); let d = target - this.face; d = Math.atan2(Math.sin(d), Math.cos(d)); this.face += d * Math.min(1, dt * 12); }
    if (this.model) { this.model.rotation.y = this.face; this.mixer.update(dt);
      this.play(!this.onGround && this.vel.y > -2 || this.airTime > 0.25 ? 'Air' : speed > 4 ? 'Run' : speed > 0.2 ? 'Walk' : 'Idle');
      if (this.actions.Walk) this.actions.Walk.timeScale = Math.max(0.6, speed / WALK); }
    this.airTime = this.onGround ? 0 : (this.airTime || 0) + dt;
    this.updateCamera(dt);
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
  updateCamera(dt, riding = false) {
    const head = this.root.position.clone().add(new THREE.Vector3(0, 1.55, 0));
    const dir = new THREE.Vector3(Math.sin(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), Math.cos(this.yaw) * Math.cos(this.pitch));
    let d = riding ? (this.riding.st.s.ride === 'metro' ? 2.6 : Math.max(this.dist, 5.5)) : this.dist; this.ray.set(head, dir); this.ray.far = d;
    const hit = riding ? null : this.ray.intersectObject(this.collider, false)[0]; if (hit) d = Math.max(0.6, hit.distance - 0.25);
    this.camDist = this.camDist === undefined ? d : THREE.MathUtils.lerp(this.camDist, d, Math.min(1, dt * (d < this.camDist ? 18 : 4)));
    this.camera.position.copy(head).addScaledVector(dir, this.camDist); this.camera.lookAt(head);
  }
}

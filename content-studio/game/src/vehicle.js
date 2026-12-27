// v4 driving: Avir's sedan + 4x4 from the villa porch and an auto rickshaw at Avir Nagar. Arcade physics: throttle,
// brake/reverse, speed-sensitive steering, ground following and wall bumps by raycasts against the world BVH, spinning
// and steering wheels, a chase camera. Phones drive with the joystick (steer) + GAS / BRAKE pedals.
import * as THREE from 'three';

const up = new THREE.Vector3(0, 1, 0);
const SPECS = { Sedan: { len: 5.2, half: 0.95, base: 3.0, top: 27, acc: 7.5, label: 'Avir’s sedan' }, SUV: { len: 4.9, half: 1.0, base: 2.9, top: 24, acc: 6.5, label: 'Avir’s 4x4' },
                Auto: { len: 2.6, half: 0.7, base: 1.9, top: 13, acc: 4.5, label: 'Auto rickshaw' },
                Hatch: { len: 4.0, half: 0.88, base: 2.5, top: 24, acc: 7.0, label: 'this car' },
                Bike: { len: 2.0, half: 0.4, base: 1.35, top: 26, acc: 8.5, label: 'Avir’s bike', bike: true } };
export class Garage {
  constructor(scene, collider) { this.scene = scene; this.collider = collider; this.cars = []; this.ray = new THREE.Raycaster(); this.ray.firstHitOnly = true; }
  add(kind, obj) {
    const s = SPECS[kind]; obj.updateMatrixWorld(true);
    const fwd = new THREE.Vector3(1, 0, 0).applyQuaternion(obj.getWorldQuaternion(new THREE.Quaternion())); fwd.y = 0; fwd.normalize();
    const pos = obj.getWorldPosition(new THREE.Vector3()); const holder = new THREE.Group(); holder.position.copy(pos);
    this.scene.add(holder); holder.rotation.y = Math.atan2(-fwd.z, fwd.x);
    const inner = obj; this.scene.attach(inner); holder.attach(inner);      // keep the model's pose under a yaw-only holder
    const wheels = [], front = [];
    inner.traverse((o) => { if (/Wheel\d(-1|1)$/.test(o.name)) wheels.push(o); });
    if (wheels.length) { const xs = wheels.map((w) => w.position.x); const mid = (Math.max(...xs) + Math.min(...xs)) / 2; for (const w of wheels) if (w.position.x > mid) front.push(w); }
    const car = { kind, s, holder, inner, wheels, front, v: 0, steer: 0, yaw: holder.rotation.y, label: s.label, baseQ: wheels.map((w) => w.quaternion.clone()), spin: 0 };
    this.cars.push(car); return car;
  }
  forward(car) { return new THREE.Vector3(Math.cos(car.yaw), 0, -Math.sin(car.yaw)); }
  nearest(p, max = 3.4) {      // distance to the car's body box (not its centre), same floor level only
    let best = null, bd = max;
    for (const c of this.cars) { const d = p.clone().sub(c.holder.position); if (Math.abs(d.y) > 1.6) continue; const f = this.forward(c);
      const along = Math.abs(d.x * f.x + d.z * f.z), lat = Math.abs(-d.x * f.z + d.z * f.x); const dd = Math.max(along - c.s.len / 2, lat - c.s.half, 0); if (dd < bd) { bd = dd; best = c; } }
    return best;
  }
  drive(car, dt, inp, npcs) {
    const s = car.s, f = this.forward(car);
    // throttle / brake / reverse
    const t = inp.throttle; let a = 0;
    if (t > 0.05) a = car.v < -0.5 ? 12 * t : s.acc * t * (1 - Math.max(0, car.v) / s.top);
    else if (t < -0.05) a = car.v > 0.5 ? 12 * t : 4 * t * (1 + car.v / 6);
    if (inp.handbrake) a += -Math.sign(car.v) * 14;
    car.v += a * dt; car.v -= car.v * 0.12 * dt + Math.sign(car.v) * Math.min(Math.abs(car.v), 0.8 * dt);
    if (Math.abs(car.v) < 0.05 && Math.abs(t) < 0.05) car.v = 0;
    car.steer += (inp.steer - car.steer) * Math.min(1, dt * 6);
    const maxA = 0.6 * (1 - Math.min(0.65, Math.abs(car.v) / 32)); const ang = car.steer * maxA;
    car.yaw += (car.v / s.base) * Math.tan(ang) * dt;
    // walls ahead/behind: three rays at bumper height
    const p = car.holder.position; const dir = car.v >= 0 ? f : f.clone().negate(); const lat = new THREE.Vector3(-f.z, 0, f.x);
    const reach = s.len / 2 + Math.abs(car.v) * dt + 0.25; let hit = false;
    for (const o of [-0.8, 0, 0.8]) {
      const from = p.clone().addScaledVector(lat, o * s.half).add(new THREE.Vector3(0, 0.55, 0));
      this.ray.set(from, dir); this.ray.far = reach; if (this.ray.intersectObject(this.collider, false)[0]) hit = true;
    }
    for (const n of npcs) { const q = n.mesh ? n.mesh.position : n; const d = q.clone().sub(p); d.y = 0; if (d.length() < s.len / 2 + 2.2 && d.dot(dir) > 0) hit = true; }
    if (hit) { car.v = -car.v * 0.25; } else p.addScaledVector(f, car.v * dt);
    // ground: front + rear axle rays
    const gy = (o) => { const from = p.clone().addScaledVector(f, o).add(new THREE.Vector3(0, 2.2, 0)); this.ray.set(from, new THREE.Vector3(0, -1, 0)); this.ray.far = 6; const h = this.ray.intersectObject(this.collider, false)[0]; return h ? h.point.y : null; };
    const yf = gy(s.base / 2), yr = gy(-s.base / 2);
    if (yf !== null && yr !== null) { const y = (yf + yr) / 2; p.y += (y - p.y) * Math.min(1, dt * 12); car.holder.rotation.z = Math.atan2(yf - yr, s.base); }
    car.holder.rotation.y = car.yaw;
    // wheels: roll + front steer
    car.spin -= car.v * dt / 0.36;
    car.wheels.forEach((w, i) => { const q = car.baseQ[i].clone(); const st = car.front.includes(w) ? new THREE.Quaternion().setFromAxisAngle(up, ang) : new THREE.Quaternion();
      w.quaternion.copy(st).multiply(q).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), car.spin)); });
    if (s.bike) { car.lean = (car.lean || 0) + (-car.steer * Math.min(1, Math.abs(car.v) / 8) * 0.38 - (car.lean || 0)) * Math.min(1, dt * 5); car.inner.rotation.x = car.lean; }
    return { speed: car.v, hit };
  }
  chase(car, camera, dt, orbit = 0) {
    const f = this.forward(car); const back = f.clone().applyAxisAngle(up, orbit).multiplyScalar(-(car.s.len + 3.2));
    const want = car.holder.position.clone().add(back).add(new THREE.Vector3(0, 2.4 + car.s.len * 0.12, 0));
    const eye = car.holder.position.clone().add(new THREE.Vector3(0, 1.6, 0)); const d = want.clone().sub(eye); const L = d.length();   // keep the camera out of walls
    this.ray.set(eye, d.normalize()); this.ray.far = L; const h = this.ray.intersectObject(this.collider, false)[0];
    if (h) want.copy(eye).addScaledVector(d, Math.max(1.5, h.distance - 0.4));
    camera.position.lerp(want, Math.min(1, dt * (h ? 12 : 5))); camera.lookAt(car.holder.position.clone().addScaledVector(f, 2).add(new THREE.Vector3(0, 1.0, 0)));
  }
  pushOut(p, r = 0.35) {   // keep walkers out of parked cars
    for (const c of this.cars) {
      const f = this.forward(c), lat = new THREE.Vector3(-f.z, 0, f.x); const d = p.clone().sub(c.holder.position); if (Math.abs(d.y) > 2) continue;
      const a = d.dot(f), b = d.dot(lat), hl = c.s.len / 2 + r, hw = c.s.half + r;
      if (Math.abs(a) < hl && Math.abs(b) < hw) { const pa = hl - Math.abs(a), pb = hw - Math.abs(b); if (pa < pb) p.addScaledVector(f, Math.sign(a) * pa); else p.addScaledVector(lat, Math.sign(b) * pb); }
    }
  }
}

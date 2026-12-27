// v6 "life" layer: wallet + bag + hunger, the road network, RozBazaar vegetable delivery by an auto rider (drives to you,
// phones you, walks up and hands over the bag), auto rides as a passenger, talking to people, eating, and cooking at home.
import * as THREE from 'three';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { makeBag } from './actions13.js';

// ---------------- persistent state
const KEY = 'avirLife';
export function loadState() {
  let d = {}; try { d = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { /* private mode */ }
  return Object.assign({ money: 500, hunger: 80, bag: {}, orders: 0 }, d);
}
export function saveState(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* ignore */ } }

export const VEG = [   // RozBazaar catalogue (game prices)
  ['tomato', 'Tomato · टमाटर', '🍅', 40], ['onion', 'Onion · प्याज़', '🧅', 35], ['potato', 'Potato · आलू', '🥔', 30], ['palak', 'Spinach · पालक', '🥬', 20],
  ['bhindi', 'Okra · भिंडी', '🫛', 50], ['gobhi', 'Cauliflower · गोभी', '🥦', 45], ['dhania', 'Coriander · धनिया', '🌿', 10], ['mirchi', 'Green chilli · मिर्ची', '🌶️', 10],
];
export const FOOD = {   // what each stall sells to eat: [label, price, hunger +]
  AREA_shop_4: ['Cutting chai + vada pav', 30, 35], AREA_chai_station: ['Chai + samosa', 25, 30], AREA_shop_1: ['Kaju katli', 40, 15], AREA_shop_5: ['Meetha paan', 30, 5],
  AREA_shop_0: ['Biscuits + namkeen', 30, 20],
};

// ---------------- road network (three.js coords, y = road level). Drive on the left: 1.8 m left of the centre line.
const N = { A: [-130, 5.6], B: [-100, 5.6], C: [18.6, 5.6], D: [163, 5.6], E: [247, 5.6], F: [474, 5.6], G: [520, 5.6], H: [640, 5.6], M: [820, 5.6],
            I: [640, 70], J: [640, 130], K: [-100, 134] };   // main road z 3.8-7.4, avenue x 638-642, south road x -100 to the station
const EDGES = [['A', 'B'], ['B', 'C'], ['C', 'D'], ['D', 'E'], ['E', 'F'], ['F', 'G'], ['G', 'H'], ['H', 'M'], ['H', 'I'], ['I', 'J'], ['B', 'K']];
export const PLACES = { villa: ['Avir’s Villa', 'C'], station: ['Avir Nagar station', 'K'], chowk: ['Avir Chowk metro', 'E'], roz: ['RozBazaar HQ', 'G'], market: ['Cyber City market', 'I'], halt: ['Cyber City halt', 'J'] };
const RY = -0.14;
function nearestOnRoad(p) {
  let best = null;
  for (const [a, b] of EDGES) {
    const A = N[a], B = N[b]; const dx = B[0] - A[0], dz = B[1] - A[1]; const L2 = dx * dx + dz * dz;
    const t = Math.max(0, Math.min(1, ((p.x - A[0]) * dx + (p.z - A[1]) * dz) / L2)); const x = A[0] + dx * t, z = A[1] + dz * t; const d = Math.hypot(p.x - x, p.z - z);
    if (!best || d < best.d) best = { d, x, z, a, b, t };
  }
  return best;
}
function dijkstra(from) {
  const dist = {}, prev = {}, Q = new Set(Object.keys(N)); for (const k of Q) dist[k] = Infinity; dist[from] = 0;
  while (Q.size) { let u = null; for (const k of Q) if (u === null || dist[k] < dist[u]) u = k; Q.delete(u);
    for (const [a, b] of EDGES) { const v = a === u ? b : b === u ? a : null; if (!v || !Q.has(v)) continue; const w = Math.hypot(N[a][0] - N[b][0], N[a][1] - N[b][1]);
      if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; prev[v] = u; } } }
  return { dist, prev };
}
function routeNodes(from, to) { const { prev } = dijkstra(from); const out = [to]; while (out[0] !== from && prev[out[0]]) out.unshift(prev[out[0]]); return out; }
// polyline from node `from` to an arbitrary road point `target` ({x,z,a,b}); centre line, the follower keeps left
export function route(from, target) {
  const viaA = routeNodes(from, target.a), viaB = routeNodes(from, target.b);
  const len = (r) => r.reduce((s, k, i) => s + (i ? Math.hypot(N[k][0] - N[r[i - 1]][0], N[k][1] - N[r[i - 1]][1]) : 0), 0);
  const la = len(viaA) + Math.hypot(N[target.a][0] - target.x, N[target.a][1] - target.z), lb = len(viaB) + Math.hypot(N[target.b][0] - target.x, N[target.b][1] - target.z);
  const r = (la <= lb ? viaA : viaB).map((k) => new THREE.Vector3(N[k][0], RY, N[k][1])); r.push(new THREE.Vector3(target.x, RY, target.z)); return r;
}
export function nodePoint(k) { return { x: N[k][0], z: N[k][1], a: k, b: k }; }
export function nearestNode(p) { let b = null, bd = 1e9; for (const [k, v] of Object.entries(N)) { const d = Math.hypot(p.x - v[0], p.z - v[1]); if (d < bd) { bd = d; b = k; } } return b; }

// a vehicle that follows a polyline (keeps left), slows into corners and at the end
class Follower {
  constructor(obj, path, speed = 10, lane = 1.8, short = 0.6) { this.o = obj; this.short = short; this.path = path; this.i = 1; this.v = 0; this.vmax = speed; this.done = false; this.lane = lane;
    this.c = path[0].clone(); this.off = new THREE.Vector3(); if (path[1]) { const d = path[1].clone().sub(path[0]); d.y = 0; if (d.lengthSq() > 0.01) obj.rotation.y = Math.atan2(d.x, d.z); }
    this.place(); }
  place() { const y = this.o.rotation.y; this.off.set(Math.cos(y), 0, -Math.sin(y)).multiplyScalar(this.lane); this.o.position.copy(this.c).add(this.off); this.o.position.y = RY; }
  update(dt) {
    if (this.done) return; const tgt = this.path[this.i]; const p = this.c;
    const d = new THREE.Vector3(tgt.x - p.x, 0, tgt.z - p.z); const dist = d.length();
    const last = this.i === this.path.length - 1; const want = last ? Math.min(this.vmax, Math.sqrt(2 * 3 * Math.max(0, dist - this.short)) + 0.5) : Math.min(this.vmax, 4 + dist * 0.5);
    this.v += Math.sign(want - this.v) * Math.min(Math.abs(want - this.v), 6 * dt);
    if (dist < (last ? this.short : 2.5)) { if (last) { this.done = true; this.v = 0; this.place(); return; } this.i++; return; }
    d.normalize(); const yaw = Math.atan2(d.x, d.z); let dy = yaw - this.o.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.o.rotation.y += dy * Math.min(1, dt * 3.5);
    p.addScaledVector(d, Math.min(dist, this.v * dt)); this.place();
  }
  centre() { return this.c.clone(); }
}

// ---------------- the life manager
export class Life {
  constructor({ scene, player, humans, npcT, sound, toast, ui }) {
    Object.assign(this, { scene, player, humans, npcT, sound, toast, ui });
    this.s = loadState(); this.delivery = null; this.ride = null; this.talk = null; this.cooking = null; this.eatT = 0;
    this.hungerT = 0;
  }
  save() { saveState(this.s); }
  money(d) { this.s.money = Math.max(0, this.s.money + d); this.save(); this.ui.refresh(); }
  makeAuto() {      // visual auto rickshaw (model faces +z) in a holder whose +z is forward
    const g = new THREE.Group(); const m = this.npcT.NPC_Auto.clone(true); m.traverse((o) => { if (o.isMesh) o.castShadow = true; }); g.add(m); this.scene.add(g); return g;
  }
  makeRider() {
    const rig = this.humans.rig, c = skClone(rig); const show = this.humans.rider ?? 3;
    c.traverse((o) => { if (o.isSkinnedMesh) { o.visible = +o.name.split('_')[1] === show; o.material = this.humans.mat; o.castShadow = true; o.frustumCulled = false; } });
    const mixer = new THREE.AnimationMixer(c); const a = { walk: mixer.clipAction(this.humans.clips.Walk), idle: mixer.clipAction(this.humans.clips.Talk || this.humans.clips.Idle) };
    a.idle.play(); this.scene.add(c);
    const bag = makeBag(); bag.scale.setScalar(1.15); const hand = c.getObjectByName('RightHand'); if (hand) { bag.position.set(0.03, 0.02, 0.06); hand.add(bag); } else { bag.position.set(0.22, 0.95, 0.12); c.add(bag); }   // the rider carries the RozBazaar bag
    return { obj: c, mixer, a, state: 'idle', bag };
  }
  // ---- RozBazaar order: a rider leaves RozBazaar HQ in an auto, drives to the road nearest Avir, calls, walks up, hands over
  order(cart) {
    const total = cart.reduce((s, [k, q]) => s + q * VEG.find((v) => v[0] === k)[3], 0);
    if (!total) return 'Cart is empty'; if (total > this.s.money) return 'Not enough money in the wallet';
    if (this.delivery) return 'A delivery is already on the way';
    this.money(-total); this.s.orders++; this.save();
    const auto = this.makeAuto(); const tgt = nearestOnRoad(this.player.root.position);
    this.delivery = { cart, total, auto, f: new Follower(auto, route('G', tgt), 11, 1.8, 6), tgt, state: 'driving', t: 0, rider: null, name: ['Ramesh', 'Suresh', 'Imran', 'Pinki'][this.s.orders % 4] };
    this.toast(`🛒 Order placed · ₹${total} · ${this.delivery.name} is coming on an auto`); this.sound.coin(); return null;
  }
  bookRide(placeKey) {
    if (this.ride) return 'A ride is already booked';
    const p = this.player.root.position; const tgt = nearestOnRoad(p); const startNode = ['H', 'D', 'B', 'K', 'F'].sort((a, b) => Math.abs(Math.hypot(N[a][0] - p.x, N[a][1] - p.z) - 160) - Math.abs(Math.hypot(N[b][0] - p.x, N[b][1] - p.z) - 160))[0];
    const auto = this.makeAuto(); this.ride = { place: placeKey, auto, f: new Follower(auto, route(startNode, tgt), 11, 1.8, 5), state: 'coming', tgt };
    this.toast(`🛺 Auto booked to ${PLACES[placeKey][0]} — it’s on the way`); return null;
  }
  // call UI hooks (set by main): ui.incoming(name, text, onAccept)
  update(dt, ctx) {
    const p = this.player.root.position;
    // hunger: slowly goes down (faster when running); nudge when low
    this.hungerT += dt; if (this.hungerT > 10) { this.hungerT = 0; this.s.hunger = Math.max(0, this.s.hunger - (ctx.running ? 2 : 1)); this.save(); this.ui.refresh();
      if (this.s.hunger === 20) this.toast('🍛 Bhookh lagi hai! Chai-samosa ya ghar ka khana?'); }
    // eating / cooking timers
    if (this.eatT > 0) { this.eatT -= dt; if (this.eatT <= 0) { this.player.mode = 'walk'; } }
    if (this.cooking) { this.cooking.t -= dt; if (this.cooking.t <= 0) { this.cooking = null; this.s.cooked = (this.s.cooked || 0) + 1; this.save(); this.toast('🍲 Sabzi ready! Eat it at the island counter'); this.sound.fanfare(); this.ui.refresh(); } }
    // delivery
    const D = this.delivery;
    if (D) {
      D.t += dt;
      if (D.state === 'driving') {
        D.f.update(dt); if (D.f.done) { D.state = 'calling'; D.t = 0; this.ui.incoming(`${D.name} · RozBazaar Delivery`, '📞 Bhaiya, main aa gaya! Aapka order le aaya hoon, bahar aa jaiye.', () => { D.state = 'walking'; D.rider = this.makeRider(); D.rider.obj.position.copy(D.auto.position).add(new THREE.Vector3(1.4, 0, 0)); }); }
      } else if (D.state === 'calling') { if (D.t > 25) { D.state = 'walking'; D.rider = this.makeRider(); D.rider.obj.position.copy(D.auto.position).add(new THREE.Vector3(1.4, 0, 0)); } }
      else if (D.state === 'walking' || D.state === 'back') {
        const r = D.rider; const goal = D.state === 'walking' ? p.clone() : D.auto.position.clone(); const d = goal.sub(r.obj.position); d.y = 0; const dist = d.length();
        const reach = D.state === 'walking' ? 1.2 : 1.0; const far = D.state === 'walking' && r.obj.position.distanceTo(D.auto.position) > 40;
        if (dist > reach && !far) { d.normalize(); r.obj.position.addScaledVector(d, 1.5 * dt); r.obj.rotation.y = Math.atan2(d.x, d.z); if (r.state !== 'walk') { r.a.idle.fadeOut(0.2); r.a.walk.reset().fadeIn(0.2).play(); r.state = 'walk'; } }
        else { if (r.state !== 'idle') { r.a.walk.fadeOut(0.2); r.a.idle.reset().fadeIn(0.2).play(); r.state = 'idle'; } r.obj.rotation.y = Math.atan2(p.x - r.obj.position.x, p.z - r.obj.position.z); }
        r.obj.position.y = Math.abs(p.y - r.obj.position.y) < 3 && D.state === 'walking' && dist < 6 ? p.y : r.obj.position.y;
        if (D.state === 'walking' && dist <= reach) {         // hand over the bag
          for (const [k, q] of D.cart) this.s.bag[k] = (this.s.bag[k] || 0) + q; this.save(); this.ui.refresh();
          if (r.bag) { r.bag.parent?.remove(r.bag); r.bag = null; } ctx.handBag?.();   // bag leaves the rider's hand and appears in Avir's
          ctx.receive(); this.sound.fanfare();
          this.toast(`🥬 Mil gaya! ${D.cart.map(([k, q]) => `${VEG.find((v) => v[0] === k)[2]}×${q}`).join(' ')}  —  “Dhanyavaad! RozBazaar ko 5 ⭐ dena!”`);
          D.state = 'back'; D.t = 0;
        }
        if (D.state === 'back' && dist <= 1.0 && D.t > 1) { this.scene.remove(r.obj); D.rider = null; D.state = 'leaving'; D.f = new Follower(D.auto, [D.f.centre(), ...route(nearestNode(D.f.c), nodePoint('M'))], 11); }
        r.mixer.update(dt);
      } else if (D.state === 'leaving') { D.f.update(dt); if (D.f.done || D.auto.position.distanceTo(p) > 300) { this.scene.remove(D.auto); this.delivery = null; } }
      if (D.state === 'driving' && D.t % 4 < dt) { const now = nearestOnRoad(p); if (Math.hypot(now.x - D.tgt.x, now.z - D.tgt.z) > 30) { D.tgt = now; D.f = new Follower(D.auto, [D.f.centre(), ...route(nearestNode(D.f.c), now)], 11, 1.8, 6); } }
    }
    // booked auto ride
    const R = this.ride;
    if (R) {
      R.f.update(dt);
      if (R.state === 'coming' && R.f.done) { R.state = 'waiting'; this.toast('🛺 Auto aa gaya! Walk up and press Sit'); this.sound.horn(); }
      if (R.state === 'riding') {
        const seat = R.auto.position.clone().add(new THREE.Vector3(0, 0.76, 0)).addScaledVector(new THREE.Vector3(Math.sin(R.auto.rotation.y), 0, Math.cos(R.auto.rotation.y)), -0.8);
        this.player.root.position.copy(seat); this.player.face = R.auto.rotation.y;
        if (R.f.done) { const fare = Math.max(30, Math.round(R.dist / 25)); this.money(-fare); this.toast(`🛺 Pahunch gaye: ${PLACES[R.place][0]} · fare ₹${fare}`);
          this.player.mode = 'walk'; const out = R.auto.position.clone().add(new THREE.Vector3(Math.cos(R.auto.rotation.y), 0, -Math.sin(R.auto.rotation.y)).multiplyScalar(1.5)); out.y = 0.2; this.player.teleport(out);
          R.state = 'leaving'; R.f = new Follower(R.auto, [R.f.centre(), ...route(nearestNode(R.f.c), nodePoint('M'))], 11); }
      }
      if (R.state === 'leaving' && (R.f.done || R.auto.position.distanceTo(p) > 250)) { this.scene.remove(R.auto); this.ride = null; }
    }
  }
  sitInAuto() {
    const R = this.ride; if (!R || R.state !== 'waiting') return;
    const path = [R.f.centre(), ...route(nearestNode(R.f.c), nodePoint(PLACES[R.place][1]))]; R.dist = path.reduce((s, q, i) => s + (i ? q.distanceTo(path[i - 1]) : 0), 0);
    R.f = new Follower(R.auto, path, 12); R.state = 'riding'; this.player.mode = 'passenger'; this.toast(`🛺 Chalo bhaiya, ${PLACES[R.place][0]}!`);
  }
}

// ---------------- talking: Hinglish small talk by place
const NAMES = { m: ['Ramesh', 'Arjun', 'Imran', 'Rahul', 'Vikram', 'Rohit', 'Suresh', 'Kabir', 'Manoj', 'Harpreet'], f: ['Priya', 'Sunita', 'Kavya', 'Meera', 'Anjali', 'Fatima', 'Pooja', 'Lakshmi', 'Neha', 'Simran'] };
const LINES = {
  station: [['Bhai, AVIR FAST kitne baje aayegi?', ['Board pe dekho, 2 minute mein!', 'Pata nahi yaar']], ['Aaj local mein itni bheed hai… daily ka hai!', ['Haan, office time hai', 'Main toh auto se jaunga']],
            ['Chai pi lo, station wali chai best hai ☕', ['Sahi baat!', 'Abhi nahi']]],
  metro: [['Metro A1 Cyber City jaati hai na?', ['Haan, agla stop!', 'Board check karo']], ['AC metro mein garmi se bach gaye 😅', ['Bilkul!', 'Haan yaar']]],
  villa: [['Arre Avir! Aaj naya video kab aa raha hai?', ['Jaldi aayega, subscribe karo!', 'Shooting chal rahi hai']], ['Society ka gate ab automatic hai, mast hai na?', ['Haan, ekdum smart', 'Kabhi kabhi atak jaata hai']],
          ['RozBazaar se sabzi mangwayi? 10 minute mein aa jaati hai!', ['Haan, phone se order kiya', 'Abhi karta hoon']]],
  cyber: [['Bhai yahan RozBazaar ka office hai, interview dene aaya hoon 🤞', ['All the best!', 'Tension mat lo']], ['Lunch break hai, market chalein? Vada pav mast hai', ['Chalo!', 'Baad mein']],
          ['Unfiltered Studios dekha? Avir ka studio hai!', ['Main hi Avir hoon 😎', 'Haan, ekdum cool']]],
  home: [['Arre Avir beta! Chai piyoge? ☕', ['Haan aunty, zaroor!', 'Abhi nahi, shukriya']], ['Beta, khana kha ke jaana! 🍛', ['Pakka aunty!', 'Pet bhara hai']],
         ['Tumhara naya video dekha, bahut badhiya! 📱', ['Thank you uncle! 🙏', 'Subscribe kiya?']], ['Cricket dekh rahe ho? India jeet raha hai! 🏏', ['Haan! Score kya hai?', 'Main baad mein dekhunga']]],
  office: [['Avir! Meeting 5 minute mein hai 😬', ['Aa raha hoon!', 'Slides ready hain']], ['Coffee machine phir se kharab hai ☕', ['Chai pe chalo phir', 'Main theek karta hoon']],
           ['Boss ne kaha aaj deadline hai 😅', ['Ho jayega!', 'Kal tak?']], ['Tumhara reel office mein viral hai! 🔥', ['Haha, thank you!', 'Share karo aur']]],
  any: [['Namaste! Kaise ho?', ['Badhiya! Aap?', 'Sab mast']], ['Aaj mausam accha hai na?', ['Haan, ghoomne ka din hai', 'Baarish aa sakti hai']]],
};
export function placeOf(p) { if (p.y < -3) return 'metro'; if (p.z > 120) return 'station'; if (p.x > 450) return 'cyber'; if (Math.abs(p.x) < 180 && p.z < 60) return 'villa'; return 'any'; }
export function makeTalk(p, seed, fem, place) { const pool = place ? LINES[place] : [...LINES[placeOf(p)], ...LINES.any]; const k = Math.abs(seed) % pool.length; return { name: (fem ? NAMES.f : NAMES.m)[Math.abs(seed * 7) % 10], line: pool[k][0], replies: pool[k][1] }; }

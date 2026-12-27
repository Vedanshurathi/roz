// Avir World v4 — open world: Avir's villa society, Avir Nagar railway, Avir Chowk + Cyber City metro, Cyber City.
// v4: realistic animated people, driving (Avir's cars + an auto), walk-in trains, opening gate + front door, benches,
// chai, a phone-first control layout, distance culling for phones. Phase 3 look: post FX, day/night, rain, sound.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from 'three-mesh-bvh';
import { makeTextures } from './textures.js';
import { loadWorld, updateTrains, trainLocal, pushOutOfTrains, cullWorld, FLAT } from './world.js';
import { loadNPC, updateNPC } from './npc.js';
import { loadHumans, updateHumans } from './humans.js';
import { Garage } from './vehicle.js';
import { Player } from './player.js';
import { Atmosphere } from './atmosphere.js';
import { Sound } from './audio.js';
import { Missions } from './missions.js';

THREE.Mesh.prototype.raycast = acceleratedRaycast;
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
const params = new URLSearchParams(location.search);
const ASSETS = params.get('assets') || './assets';
const isTouch = params.has('touch') || matchMedia('(pointer: coarse)').matches; if (isTouch) document.body.classList.add('touch');
const $ = (id) => document.getElementById(id);

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: params.has('shot') });
renderer.setPixelRatio(Math.min(devicePixelRatio, isTouch ? 1.6 : 2)); renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE[params.get('tm') || 'ACESFilmicToneMapping']; renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xb9c8d8, 120, 650);
const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.1, 1500);
let ATM = null;
const fitCam = () => { camera.aspect = innerWidth / innerHeight; camera.fov = innerHeight > innerWidth ? 74 : 62; camera.updateProjectionMatrix(); };
addEventListener('resize', () => { fitCam(); renderer.setSize(innerWidth, innerHeight); ATM?.resize(); }); fitCam();

const sky = new Sky(); sky.scale.setScalar(4000); scene.add(sky);
const u = sky.material.uniforms; u.turbidity.value = 6; u.rayleigh.value = 1.4; u.mieCoefficient.value = 0.004; u.mieDirectionalG.value = 0.85;
const pmrem = new THREE.PMREMGenerator(renderer); scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x4a4030, 0.9); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff1dc, 3.2); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 260 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04;
scene.add(sun); scene.add(sun.target);

const bar = document.querySelector('#bar i'), lmsg = $('lmsg');
const setP = (p, msg) => { bar.style.width = `${Math.round(p * 100)}%`; if (msg) lmsg.textContent = msg; };
makeTextures();
setP(0.02, 'Loading Avir’s world (villa, stations, Cyber City)…');
const W = await loadWorld(scene, `${ASSETS}/${isTouch && !params.has('full') ? 'world_lite.glb' : 'world.glb'}`, (p) => setP(0.05 + p * 0.6));
setP(0.7, 'Loading people and traffic…');
const gameplay = await fetch(`${ASSETS}/gameplay.json`).then((r) => r.json()).catch(() => ({ crowd: [], benches: [] }));
const NPC = await loadNPC(scene, `${ASSETS}/npc.glb`, { peds: 0, cars: isTouch ? 14 : 26 });
const HUM = await loadHumans(scene, `${ASSETS}/humans.glb`, gameplay.crowd, { walkers: isTouch ? 14 : 34, lowShadow: isTouch });
setP(0.86, 'Loading Avir…');
const player = new Player(scene, camera, W.collider); await player.load(`${ASSETS}/${isTouch && !params.has("full") ? "avir_game_lite.glb" : "avir_game.glb"}`);
player.spawn = (W.markers.SPAWN || new THREE.Vector3(18.6, 0.2, 4.5)).clone().add(new THREE.Vector3(0, 0.3, 0)); player.teleport(player.spawn.clone());
player.bindInput(isTouch ? $('pad') : renderer.domElement, isTouch);

// ---------------- cars: Avir's two from the villa porch + an auto rickshaw at Avir Nagar
const garage = new Garage(scene, W.collider);
if (W.drives.Sedan) garage.add('Sedan', W.drives.Sedan);
if (W.drives.SUV) garage.add('SUV', W.drives.SUV);
if (NPC.T.NPC_Auto && W.markers.DRIVESPOT_auto) {
  const g = new THREE.Group(); const m = NPC.T.NPC_Auto.clone(true); m.position.set(0, 0, 0); m.rotation.set(0, Math.PI / 2, 0); g.add(m);
  m.traverse((o) => { if (o.isMesh) o.castShadow = true; }); g.position.copy(W.markers.DRIVESPOT_auto); scene.add(g); garage.add('Auto', g);
}
// ---------------- doors: sliding drive gate + walk gate, the pivoting front door
const DOORS = [];
for (const [k, d] of Object.entries(W.doors)) {
  const box = new THREE.Box3().setFromObject(d); const kind = k.startsWith('Gate') ? 'slide' : 'swing';
  DOORS.push({ k, o: d, kind, box, open: 0, target: 0, p0: d.position.clone(), r0: d.rotation.y, slide: k === 'GateDrive' ? 6.9 : 1.15, center: box.getCenter(new THREE.Vector3()),
               name: k === 'GateDrive' ? 'gate' : k === 'GateWalk' ? 'side gate' : 'front door' });
}
const benches = (gameplay.benches || []).map((b) => ({ p: new THREE.Vector3(b[0], b[1], b[2]), yaw: b[3] }));
const SHOPS = { AREA_shop_0: ['Kirana Store', '🛒 Biscuits + namkeen — ₹30'], AREA_shop_1: ['Mithai Ghar', '🍬 2 kaju katli — ₹40. Meetha ho jaaye!'],
  AREA_shop_2: ['Mobile Repair', '📱 Screen guard laga diya — ₹99'], AREA_shop_3: ['Medical Store', '💊 Bought ORS — stay hydrated!'], AREA_shop_4: ['Chai Tapri', '☕ Ek cutting chai — ₹10. Garam garam!'],
  AREA_shop_5: ['Paan Corner', '🌿 Meetha paan — ₹30'], AREA_shop_6: ['Saree House', '🥻 Just looking… window shopping!'], AREA_shop_7: ['Book Stall', '📚 Bought a comic — ₹60'],
  AREA_chai_station: ['station chai stall', '☕ Platform chai — ₹10. Train se pehle chai!'] };
const hot = window.claude?.hot;     // keep Avir's spot when a new version reloads the page
hot?.snapshot?.(() => ({ p: player.root.position.toArray(), yaw: player.yaw }));
hot?.ready?.((d) => { if (d && Array.isArray(d.p)) { player.teleport(new THREE.Vector3(...d.p)); if (typeof d.yaw === 'number') player.yaw = d.yaw; } });
const TRAVEL = { villa: player.spawn.clone(), rail: (W.markers.AREA_Avir_Nagar_Station || new THREE.Vector3()).clone().add(new THREE.Vector3(-30, 1.6, 0)),
                 metro: (W.markers.AREA_Avir_Chowk_Metro || new THREE.Vector3()).clone().add(new THREE.Vector3(4, 0.3, 0)),
                 cyber: (W.markers.AREA_Cyber_City || new THREE.Vector3(640, 0, 5.6)).clone().add(new THREE.Vector3(-150, 0.3, 0)) };
const AREAS = [['AREA_co_roz', 'RozBazaar HQ', 'Lobby · Cyber City', 13], ['AREA_co_unf', 'Unfiltered Studios', 'Avir’s creator studio', 12],
               ['AREA_co_nova', 'Nova Bank', 'Lobby', 13], ['AREA_co_bai', 'Bharat AI Labs', 'Lobby', 12], ['AREA_co_sky', 'Skyline Infotech', 'Lobby', 14],
               ['AREA_co_ganga', 'Ganga Motors', 'EV showroom', 14],
               ...['Kirana Store', 'Mithai Ghar', 'Mobile Repair', 'Medical Store', 'Chai Tapri', 'Paan Corner', 'Saree House', 'Book Stall'].map((n, k) => [`AREA_shop_${k}`, n, 'Market street', 5]),
               ['AREA_Avir_Villa', 'Avir’s Villa', 'Green Meadows Society', 45], ['AREA_Avir_Nagar_Station', 'अविर नगर · Avir Nagar', 'Railway station', 110],
               ['AREA_Cyber_City_Metro', 'साइबर सिटी · Cyber City', 'Metro station', 26], ['AREA_Cyber_City_Halt', 'साइबर सिटी · Cyber City', 'Railway halt', 90],
               ['AREA_Avir_Chowk_Metro', 'अविर चौक · Avir Chowk', 'Metro station', 40], ['AREA_Cyber_City', 'Cyber City', 'Business district', 190]];

const savedQ = (() => { try { return localStorage.getItem('avirQuality'); } catch { return null; } })();
ATM = new Atmosphere({ renderer, scene, camera, sky, sun, hemi, quality: params.get('q') || savedQ || (isTouch ? 'fast' : 'med') });
ATM.lamps = W.lamps; ATM.collect(scene); ATM.flatEm = FLAT.userData.uEm;
if (params.has('t')) ATM.time = +params.get('t'); if (params.has('rain')) { ATM.rainTarget = ATM.rain = 1; }
const SND = new Sound(); const MIS = new Missions(scene, W.markers, SND);
const qName = { fast: '⚡ Fast', med: '✨ HD', hd: '💎 Ultra' };
const setQ = (q) => { ATM.setQuality(q); $('bq').textContent = qName[q]; try { localStorage.setItem('avirQuality', q); } catch {} };
$('bq').textContent = qName[ATM.quality];
const tap = (id, fn) => $(id).addEventListener('click', (e) => { e.stopPropagation(); fn(e); });
tap('bq', () => setQ({ fast: 'med', med: 'hd', hd: 'fast' }[ATM.quality]));
tap('bt', () => { ATM.time = (Math.floor(ATM.time / 6) * 6 + 6 + 0.5) % 24; });
tap('br', () => { ATM.rainTarget = ATM.rainTarget > 0 ? 0 : 1; $('br').classList.toggle('on', ATM.rainTarget > 0); });
tap('bs', () => { $('bs').textContent = SND.toggle() ? '🔊 Sound' : '🔇 Muted'; });
tap('bfs', () => { const el = document.documentElement; try { (document.fullscreenElement ? document.exitFullscreen() : el.requestFullscreen?.({ navigationUI: 'hide' }))?.catch?.(() => {}); } catch { /* refused */ } });
tap('bmenu', () => { $('menu').style.display = $('menu').style.display === 'block' ? 'none' : 'block'; $('mlist').style.display = 'none'; });
document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); if (player.mode !== 'walk') leaveMode(); player.teleport(TRAVEL[b.dataset.go].clone()); $('menu').style.display = 'none'; }));
setP(1, 'Ready'); console.log('world stats', JSON.stringify({ ...W.stats, crowd: HUM.nInst, walkers: HUM.walkers.length, cars: garage.cars.length, doors: DOORS.length, benches: benches.length }));

const load = $('load'), play = $('play');
const start = () => { load.style.opacity = 0; setTimeout(() => load.remove(), 700); SND.start(); };
if (params.has('shot')) start(); else { play.style.display = 'block'; bar.parentElement.style.display = 'none'; play.onclick = start; }

// ---------------- modes: walk / sit / train / car
let car = null; const orbit = 0;
function leaveMode() {
  if (player.mode === 'car' && car) { const f = garage.forward(car), lat = new THREE.Vector3(-f.z, 0, f.x); player.teleport(car.holder.position.clone().addScaledVector(lat, -(car.s.half + 0.9)).add(new THREE.Vector3(0, 0.3, 0))); car = null; document.body.classList.remove('driving'); }
  if (player.mode === 'train') player.inTrain = null;
  player.riding = null; player.mode = 'walk';
}
// walking inside a train: Avir moves in the train's own coordinates and steps out through a door when it is stopped
function trainMove(move, speed, dt) {
  const t = player.inTrain, st = t.st; const left = new THREE.Vector3(-st.fwd.z, 0, st.fwd.x); const metro = st.s.ride === 'metro';
  t.along += move.dot(st.fwd) * speed * dt; t.lat += move.dot(left) * speed * dt;
  const half = st.s.half; const atDoor = doorList(st).some((a) => Math.abs(a - t.along) < (metro ? 0.7 : 0.62));
  const stopped = Math.abs(st.v) < 0.3;
  if (metro) t.along = THREE.MathUtils.clamp(t.along, -st.s.len + 1.2, -1.2);
  else { const c = t.car; t.along = THREE.MathUtils.clamp(t.along, -c * 20.6 - 19.6, -c * 20.6 - 0.4); }
  const inner = half - 0.36;
  if (Math.abs(t.lat) > inner) {
    if (atDoor && stopped && Math.abs(t.lat) > half + 0.25) {      // stepped out onto the platform
      const p = st.o.position.clone().addScaledVector(st.fwd, t.along).addScaledVector(left, Math.sign(t.lat) * (half + 0.65)); p.y = st.o.position.y + (metro ? 1.1 : 0.9) + 0.25;
      player.mode = 'walk'; player.inTrain = null; player.riding = null; player.teleport(p); exitCooldown = 1.2; return;
    }
    if (!(atDoor && (stopped || !metro))) t.lat = Math.sign(t.lat) * inner;                 // walls (the local's doorways stay open)
    else t.lat = Math.sign(t.lat) * Math.min(Math.abs(t.lat), half + (stopped ? 0.3 : 0.1));
  }
  placeInTrain();
}
let exitCooldown = 0;
function placeInTrain() { const t = player.inTrain, st = t.st; const left = new THREE.Vector3(-st.fwd.z, 0, st.fwd.x);
  player.root.position.copy(st.o.position).addScaledVector(st.fwd, t.along).addScaledVector(left, t.lat); player.root.position.y = st.o.position.y + (st.s.ride === 'metro' ? 1.12 : 0.94); }
function doorList(st) {
  const out = [];
  if (st.s.ride === 'metro') { for (let c = 0; c < 4; c++) for (let d = 0; d < 4; d++) out.push(-10.5 - c * 21.8 - 7.9 + d * 5.27); return out; }
  for (let c = 0; c * 20.6 < st.s.len; c++) for (let d = 0; d < 3; d++) out.push(-c * 20.6 - 16.6 + d * 6.6); return out;
}
function tryEnterTrain() {      // walk into an open doorway of a stopped local / metro
  if (exitCooldown > 0) return false;
  const p = player.root.position;
  for (const st of W.trains) {
    if (!st.s.ride || Math.abs(st.v) > 0.3) continue;
    const { along, lat } = trainLocal(st, p); const half = st.s.half; if (Math.abs(p.y - st.o.position.y - 1) > 2) continue;
    if (along > -0.5 || along < -st.s.len + 0.5 || Math.abs(lat) > half + 0.55) continue;
    const near = doorList(st).find((a) => Math.abs(a - along) < 0.75);
    if (near !== undefined) {
      player.inTrain = { st, along: near, lat: Math.sign(lat || 1) * (half - 0.4), car: Math.max(0, Math.floor(-near / 20.6)) };
      player.riding = player.inTrain; player.mode = 'train'; SND.coin(); MIS.toast(st.s.ride === 'metro' ? '🚇 In Metro A1 — step out at the next station' : '🚆 In the Avir Local — hold on at the door!'); return true;
    }
  }
  return false;
}
// ---------------- context action (E / big yellow button)
const actEl = $('bact'), promptEl = $('prompt');
function findAction() {
  const p = player.root.position;
  if (player.mode === 'car') return Math.abs(car.v) < 2.5 ? ['Get out', 'E · Get out of the car', leaveMode] : null;
  if (player.mode === 'sit') return ['Stand up', 'E · Stand up', () => { player.mode = 'walk'; player.root.position.addScaledVector(new THREE.Vector3(Math.sin(player.face), 0, Math.cos(player.face)), 0.55); }];
  if (player.mode === 'train') { const st = player.inTrain.st; return Math.abs(st.v) < 0.3 ? null : null; }
  const c = garage.nearest(p, 2.2);
  if (c) return ['Drive', `E · Drive ${c.label}`, () => { car = c; player.mode = 'car'; document.body.classList.add('driving'); MIS.toast(`🚗 ${c.label} — ${isTouch ? 'joystick steers · GAS / BRAKE' : 'W/S throttle · A/D steer · Space handbrake'}`); }];
  for (const d of DOORS) if (d.center.distanceTo(p) < 3.6) return [d.target ? 'Close' : 'Open', `E · ${d.target ? 'Close' : 'Open'} the ${d.name}`, () => { d.target = d.target ? 0 : 1; SND.tone([330], 0.15, 'triangle', 0.05); }];
  for (const b of benches) if (b.p.distanceTo(p.clone().add(new THREE.Vector3(0, 0.45, 0))) < 1.3) return ['Sit', 'E · Sit on the bench', () => {
    player.mode = 'sit'; player.face = b.yaw; player.root.position.set(b.p.x, b.p.y, b.p.z); player.sitDrop = -0.47; player.sitBack = 0.06; player.yaw = b.yaw + 0.5; player.pitch = 0.12; }];
  for (const [m, [n, msg]] of Object.entries(SHOPS)) { const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < 3.8 && Math.abs(q.y - p.y) < 3) return ['Buy', `E · Buy at ${n}`, () => { SND.coin(); MIS.toast(msg); }]; }
  return null;
}
function action() {
  const a = findAction(); const l = a ? a[0] : '';
  if (actEl.dataset.l !== l) { actEl.dataset.l = l; actEl.textContent = l; actEl.classList.toggle('show', !!a); }
  promptEl.style.display = a ? 'block' : 'none'; if (a) promptEl.textContent = a[1];
  if (player.actReq) { player.actReq = false; if (a) a[2](); }
}

// headless test hooks: ?shot=1 then window.__avir.step(seconds, {KeyW:true}) / teleport / act()
window.__avir = { player, W, NPC, HUM, garage, DOORS, get ATM() { return ATM; }, get MIS() { return MIS; }, get car() { return car; },
  step: (sec, keys = {}) => { Object.assign(player.keys, keys); const n = Math.round(sec * 30); for (let i = 0; i < n; i++) frame(1 / 30, true); player.keys = {}; ATM.forceShadow = true; render(); },
  info: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, dpr: renderer.getPixelRatio() }),
  teleport: (x, y, z, yaw) => { player.teleport(new THREE.Vector3(x, y, z)); if (yaw !== undefined) player.yaw = yaw; }, act: () => { player.actReq = true; } };
const areaEl = $('area'), trainEl = $('train'), fpsEl = $('fps'), honkEl = $('honk'), clockEl = $('clock'), kmh = $('kmh');
let lastArea = '', fpsT = 0, fpsN = 0;
const trainMeshes = []; for (const st of W.trains) st.o.traverse((o) => { if (o.isMesh) trainMeshes.push(o); });
const drawDist = isTouch ? 240 : 2000;
function frame(dt, headless = false) {
  dt = Math.min(dt, 0.05); exitCooldown = Math.max(0, exitCooldown - dt);
  const info = updateTrains(W.trains, dt);
  if (player.mode === 'train' && player.inTrain) placeInTrain();
  if (player.mode === 'walk') tryEnterTrain();
  if (player.mode === 'car') {
    const r = garage.drive(car, dt, player.carInput(), NPC.vehicles); player.root.position.copy(car.holder.position);
    garage.chase(car, camera, dt, orbit); kmh.textContent = Math.round(Math.abs(r.speed) * 3.6);
    for (const d of DOORS) if (d.k === 'GateDrive' && d.center.distanceTo(car.holder.position) < 14) d.target = 1;   // gate opens for the car
    SND.engine?.(r.speed);
  }
  if (player.mode === 'train' && performance.now() - player.lastLook > 900) {     // inside a coach the camera looks down the aisle
    const f = player.inTrain.st.fwd; const want = Math.atan2(f.x, f.z) + (Math.cos(player.face - Math.atan2(f.x, f.z)) > 0 ? Math.PI : 0);
    let dy = want - player.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); player.yaw += dy * Math.min(1, dt * 3); player.pitch += (0.1 - player.pitch) * Math.min(1, dt * 3);
  }
  player.update(dt, { trainMove, autoFollow: isTouch, camTargets: player.mode === 'train' ? trainMeshes : [] });
  if (player.mode === 'walk') { pushOutOfTrains(W.trains, player.root.position); garage.pushOut(player.root.position); }
  for (const d of DOORS) {      // doors animate, and block while closed
    d.open += Math.sign(d.target - d.open) * Math.min(Math.abs(d.target - d.open), dt * 0.8);
    if (d.kind === 'slide') d.o.position.set(d.p0.x + d.slide * d.open, d.p0.y, d.p0.z); else d.o.rotation.y = d.r0 - 1.75 * d.open;
    if (d.open < 0.85 && player.mode === 'walk') { const b = d.box.clone().expandByScalar(0.32), q = player.root.position;
      if (q.x > b.min.x && q.x < b.max.x && q.z > b.min.z && q.z < b.max.z && q.y < b.max.y) { const dz1 = q.z - b.min.z, dz2 = b.max.z - q.z; q.z = dz1 < dz2 ? b.min.z : b.max.z; } }
    if (d.open < 0.85 && player.mode === 'car' && car && d.box.clone().expandByScalar(1.2).containsPoint(car.holder.position.clone().setY(d.center.y))) car.v = -car.v * 0.3;
  }
  action();
  const honk = updateNPC(NPC, dt, player); honkEl.style.opacity = honk ? 1 : 0;
  const p = player.root.position; const under = p.y < -3;
  updateHumans(HUM, dt, [{ x: p.x, y: p.y, z: p.z, r: player.mode === 'car' ? 2.6 : 0.7 }], camera.position);
  ATM.update(dt, player, under); MIS.update(dt, player, W.trains);
  SND.update(dt, { under, rain: ATM.rain, honk, moving: player.mode === 'train' && Math.abs(player.inTrain?.st.v || 0) > 1 });
  for (const st of W.trains) if (st.departed) { st.departed = false; const d = st.o.position.distanceTo(p); if (d < 260 && (st.k !== 'MT' || under)) SND.trainHorn(d); }
  clockEl.textContent = `${ATM.night > 0.5 ? '🌙' : '☀️'} ${ATM.clock()}${ATM.rain > 0.5 ? ' 🌧️' : ''}`;
  cullWorld(W, camera.position, drawDist);
  let area = null; for (const [m, n, s, r] of AREAS) { const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < r) { area = [n, s]; break; } }
  const key = area ? area[0] + area[1] : ''; if (key !== lastArea) { lastArea = key; if (area) { areaEl.querySelector('.n').textContent = area[0]; areaEl.querySelector('.s').textContent = area[1]; } areaEl.style.opacity = area ? 1 : 0; }
  if (!headless && $('menu').style.display === 'block') trainEl.textContent = info.join('\n');
}
let lastDt = 1 / 60;
function render() { ATM.render(lastDt); }
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  if (params.has('shot')) return;
  const dt = clock.getDelta(); lastDt = dt; frame(dt); render();
  fpsN++; fpsT += dt; if (fpsT > 1) { fpsEl.textContent = `${Math.round(fpsN / fpsT)} fps`; fpsN = 0; fpsT = 0; }
});
if (params.has('shot')) render();
window.__ready = true;

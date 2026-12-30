// Avir World v4 — open world: Avir's villa society, Avir Nagar railway, Avir Chowk + Cyber City metro, Cyber City.
// v4: realistic animated people, driving (Avir's cars + an auto), walk-in trains, opening gate + front door, benches,
// chai, a phone-first control layout, distance culling for phones. Phase 3 look: post FX, day/night, rain, sound.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from 'three-mesh-bvh';
import { makeTextures, GLOBAL } from './textures.js';
import { Entrances, Grass, shedLights, crowdTrains, Bus } from './look11.js';
import { Voice } from './voice.js';
import { Actions, makeChaiCup, makeBag, makeLadle, makePan, tickPan } from './actions13.js';
import { SeaFace } from './seaface13.js';
import { Life, VEG, FOOD, PLACES, makeTalk, placeOf } from './life.js';
import { Minimap, Bubbles } from './hud7.js';
import { roofTanks, streetWires, kerbs, vendorCarts, Cows } from './look8.js';
import { Interiors, findDoors } from './interiors.js';
import { Career, TROPHIES, fmt } from './career.js';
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
const HUM = await loadHumans(scene, `${ASSETS}/humans.glb`, gameplay.crowd, { walkers: isTouch ? 14 : 34, lowShadow: isTouch, thin: isTouch });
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
if (NPC.T.NPC_Bike) {        // Avir's motorbike beside the cars in the porch, facing the gate
  const g = new THREE.Group(); const m = NPC.T.NPC_Bike.clone(true); m.rotation.set(0, Math.PI / 2, 0); g.add(m); m.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.position.set(19.25, -0.12, -1.7); g.rotation.y = -Math.PI / 2; scene.add(g); garage.add('Bike', g);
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
if (params.has('t')) ATM.time = +params.get('t'); if (params.has('exp')) ATM.expBase = +params.get('exp'); if (params.has('rain')) { ATM.rainTarget = ATM.rain = 1; }
const SND = new Sound(); const VOX = new Voice(`${ASSETS}/voice`); await VOX.ready; const MIS = new Missions(scene, W.markers, SND);
const ACT = new Actions(scene, player, camera);   // v13 chai / cooking / delivery hand-over sequences
const SEA = new SeaFace(scene); let inSea = false;   // v13 Marine Drive sea-face (self-contained walkable area)
function enterSea() { if (player.mode !== 'walk') leaveMode(); SEA.build(); SEA.group.visible = true; inSea = true; player.collider = SEA.collider; player.teleport(SEA.spawn.clone()); player.yaw = Math.PI; player.pitch = 0.08; MIS.toast('🌊 Avir Sea-Face · samundar ki hawa! Walk to the arch to head back'); }
function leaveSea() { inSea = false; SEA.group.visible = false; player.collider = W.collider; player.teleport(player.spawn.clone()); player.yaw = 0; MIS.toast('🏡 Wapas ghar'); }
const qName = { fast: '⚡ Fast', med: '✨ HD', hd: '💎 Ultra' };
const setQ = (q) => { ATM.setQuality(q); $('bq').textContent = qName[q]; try { localStorage.setItem('avirQuality', q); } catch {} };
$('bq').textContent = qName[ATM.quality];
const tap = (id, fn) => $(id).addEventListener('click', (e) => { e.stopPropagation(); fn(e); });
tap('bq', () => setQ({ fast: 'med', med: 'hd', hd: 'fast' }[ATM.quality]));
tap('bt', () => { ATM.time = (Math.floor(ATM.time / 6) * 6 + 6 + 0.5) % 24; });
tap('br', () => { ATM.rainTarget = ATM.rainTarget > 0 ? 0 : 1; $('br').classList.toggle('on', ATM.rainTarget > 0); });
tap('bs', () => { const on = SND.toggle(); VOX.on = on; $('bs').textContent = on ? '🔊 Sound' : '🔇 Muted'; });
tap('bfs', () => { const el = document.documentElement; try { (document.fullscreenElement ? document.exitFullscreen() : el.requestFullscreen?.({ navigationUI: 'hide' }))?.catch?.(() => {}); } catch { /* refused */ } });
tap('bmenu', () => { $('menu').style.display = $('menu').style.display === 'block' ? 'none' : 'block'; $('mlist').style.display = 'none'; });
document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); $('menu').style.display = 'none';
  if (b.dataset.go === 'sea') { enterSea(); return; }
  if (inSea) { inSea = false; SEA.group.visible = false; player.collider = W.collider; }
  if (player.mode !== 'walk') leaveMode(); player.teleport(TRAVEL[b.dataset.go].clone()); }));
// ---------------- v6 life: wallet + hunger, the in-game phone (RozBazaar, Auto, Bag), deliveries, calls, talking, food
const phoneEl = $('phone'), pscr = $('pscr'), callEl = $('call'), talkEl = $('talk'), trackEl = $('track'), statEl = $('stat');
const cart = {}; let phoneView = 'home', ringT = 0, callCb = null;
const vegOf = (k) => VEG.find((v) => v[0] === k);
const UI = {
  refresh() { const s = LIFE.s; s.tickets ||= { metro: 0, rail: 0 }; const lv = s.level || 1, need = 120 * lv; statEl.innerHTML = `<b class="lv">Lv ${lv}</b><u class="xpb"><u style="width:${Math.round(100 * (s.xp || 0) / need)}%"></u></u> ₹${s.money} · <i class="${s.hunger < 25 ? 'low' : ''}">🍛 ${s.hunger}%</i>${s.subs ? ` · ▶️ ${fmt(s.subs)}` : ''}`; if (phoneEl.classList.contains('open')) renderPhone(); },
  incoming(name, text, onAccept) {
    $('cname').textContent = name; $('ctext').textContent = 'Incoming call…'; callEl.classList.add('show'); $('bphone').classList.add('ring'); ringT = 0.01; callCb = { onAccept, text };
  },
};
function endCall(accepted) {
  if (!callCb) return; const c = callCb; callCb = null; ringT = 0; $('bphone').classList.remove('ring');
  if (accepted) { $('ctext').textContent = c.text; VOX.say('', 'rider_call'); if (player.mode === 'walk') { player.mode = 'pose'; player.poseClip = 'PhoneCall'; LIFE.eatT = 3.2; } setTimeout(() => callEl.classList.remove('show'), 3800); }
  else { callEl.classList.remove('show'); MIS.toast('📵 Call cut — rider is walking over anyway'); }
  c.onAccept();
}
$('cyes').addEventListener('click', (e) => { e.stopPropagation(); endCall(true); }); $('cno').addEventListener('click', (e) => { e.stopPropagation(); endCall(false); });
function trackText() {
  const D = LIFE.delivery, R = LIFE.ride, p = player.root.position;
  if (D) { const d = Math.round(D.auto.position.distanceTo(p)); return { driving: `🛺 ${D.name} · RozBazaar · ${d} m away`, calling: '📞 Rider is calling you!', walking: `🥬 ${D.name} is walking to you · ${Math.round(D.rider ? D.rider.obj.position.distanceTo(p) : d)} m`, back: '✅ Delivered', leaving: '✅ Delivered' }[D.state]; }
  if (R) { const d = Math.round(R.auto.position.distanceTo(p)); return { coming: `🛺 Auto coming · ${d} m`, waiting: '🛺 Auto is here — walk up and Sit', riding: `🛺 To ${PLACES[R.place][0]}`, leaving: '' }[R.state]; }
  return '';
}
function renderPhone() {
  const s = LIFE.s; $('ptime').textContent = ATM.clock(); let h = '';
  const back = '<div class="back" data-a="home">‹ Home</div>';
  if (phoneView === 'home') {
    const t = trackText();
    h = `<div class="wall">Avir’s Wallet<div>₹${s.money}</div><small>🍛 Hunger ${s.hunger}% · 🎒 ${Object.values(s.bag).reduce((a, b) => a + b, 0)} items</small></div>${t ? `<div class="trk">${t}</div>` : ''}
      <div class="apps"><div class="app" data-a="roz"><b style="background:#2fb35a">🥬</b>RozBazaar</div><div class="app" data-a="ride"><b style="background:#f5c518">🛺</b>Auto</div>
      <div class="app" data-a="bag"><b style="background:#6c5ce7">🎒</b>Bag</div><div class="app" data-a="food"><b style="background:#ff6b3d">🍛</b>Food</div>
      <div class="app" data-a="bonus"><b style="background:#1e90ff">💸</b>RozPay</div><div class="app" data-a="tix"><b style="background:#c0262d">🎫</b>Tickets</div><div class="app" data-a="tube"><b style="background:#e62117">▶️</b>AvirTube</div>
      <div class="app" data-a="tasks"><b style="background:#ff8a1a">🔥</b>Daily</div><div class="app" data-a="trophy"><b style="background:#c9a227">🏆</b>Trophies</div><div class="app" data-a="close"><b style="background:#444">✕</b>Close</div></div>`;
  } else if (phoneView === 'roz') {
    const total = Object.entries(cart).reduce((a, [k, q]) => a + q * vegOf(k)[3], 0);
    h = `${back}<h3>RozBazaar <small>fresh sabzi · rider on an auto</small></h3>` + VEG.map(([k, n, e, pr]) => `<div class="veg"><span class="e">${e}</span><span class="n">${n}<small>₹${pr} / pack</small></span>
      <button data-a="minus:${k}">−</button><span class="q">${cart[k] || 0}</span><button data-a="plus:${k}">+</button></div>`).join('') +
      `<button class="pbtn" data-a="order">${total ? `Order now · ₹${total}` : 'Add sabzi to the cart'}</button><small style="opacity:.6">Wallet ₹${s.money}. The rider comes to the road nearest you and calls when he arrives.</small>`;
  } else if (phoneView === 'ride') {
    h = `${back}<h3>Auto <small>book a ride, sit in the back</small></h3>` + Object.entries(PLACES).map(([k, [n]]) => `<button class="pbtn d" data-a="book:${k}">🛺 ${n}</button>`).join('') +
      '<small style="opacity:.6">Fare by distance (min ₹30). The auto pulls up on the nearest road.</small>';
  } else if (phoneView === 'bag') {
    const items = Object.entries(s.bag).filter(([, q]) => q > 0);
    h = `${back}<h3>Bag</h3>` + (items.length ? items.map(([k, q]) => `<div class="veg"><span class="e">${vegOf(k)[2]}</span><span class="n">${vegOf(k)[1]}</span><span class="q">×${q}</span></div>`).join('') : '<p style="opacity:.7">Empty — order on RozBazaar!</p>') +
      (s.cooked ? `<div class="veg"><span class="e">🍲</span><span class="n">Home-cooked sabzi</span><span class="q">×${s.cooked}</span></div>` : '') +
      '<p style="opacity:.7;font-size:12px;margin-top:8px">Cook 2 sabzi at the villa kitchen hob, then eat at the island counter.</p>';
  } else if (phoneView === 'food') {
    h = `${back}<h3>Food near you</h3>` + Object.values(FOOD).map(([n, pr, g]) => `<div class="veg"><span class="e">🍽️</span><span class="n">${n}<small>₹${pr} · hunger +${g}</small></span></div>`).join('') +
      '<p style="opacity:.7;font-size:12px">Chai Tapri & Mithai Ghar (Cyber City market), Kirana, Paan Corner, the Avir Nagar platform chai stall — or cook at home.</p>';
  } else if (phoneView === 'tube') {
    const vids = s.videos || []; const tv = vids.reduce((a, v) => a + v.views, 0);
    h = `${back}<h3>AvirTube <small>@unfilteredavir · AI creator</small></h3><div class="wall" style="background:linear-gradient(135deg,#e62117,#ff8a1a)">${fmt(s.subs || 0)} subscribers<div style="font-size:16px">${fmt(tv)} views · ${vids.length} videos</div>
      <small>${(s.subs || 0) >= 100000 ? '🥈 Silver Play Button unlocked!' : `Next: ${(s.subs || 0) < 1000 ? '1K' : (s.subs || 0) < 10000 ? '10K' : '100K Silver button'}`}</small></div>
      <button class="pbtn" data-a="rec">${CAR.rec ? '⏹ Stop & upload' : '🎥 Start recording a vlog'}</button>` +
      (vids.length ? vids.slice(0, 12).map((v) => `<div class="veg"><span class="e">🎬</span><span class="n">${v.title}<small>${fmt(v.views)} views · 👍 ${fmt(v.likes)} · ${v.secs}s · ⭐${v.quality}</small></span></div>`).join('') : '<p style="opacity:.7;font-size:13px">No videos yet. Record what you do — drive the metro, visit homes, offices, eat street food — the more you show, the more views you get.</p>');
  } else if (phoneView === 'tasks') {
    const d = s.daily || {}; h = `${back}<h3>Daily <small>🔥 ${d.streak || 1}-day streak</small></h3>` + (d.tasks || []).map((t) => `<div class="veg"><span class="e">${t.n >= t.goal ? '✅' : '⬜'}</span><span class="n">${t.label}<small>${t.n}/${t.goal} · +₹120</small></span></div>`).join('') +
      (d.claimed === false ? `<button class="pbtn g" data-a="claimd">Claim today’s ₹${d.reward}</button>` : '<small style="opacity:.6">Come back tomorrow for a bigger streak reward!</small>');
  } else if (phoneView === 'trophy') {
    h = `${back}<h3>Trophies <small>${Object.keys(s.ach || {}).length}/${TROPHIES.length}</small></h3>` + TROPHIES.map(([id, e, n, d]) => `<div class="veg" style="opacity:${s.ach?.[id] ? 1 : 0.45}"><span class="e">${s.ach?.[id] ? e : '🔒'}</span><span class="n">${n}<small>${d} · +₹200</small></span></div>`).join('');
  } else if (phoneView === 'tix') {
    const T = s.tickets || { metro: 0, rail: 0 };
    h = `${back}<h3>Tickets <small>metro token · local ticket</small></h3><div class="veg"><span class="e">🚇</span><span class="n">Metro token<small>Avir Chowk ⇄ Cyber City · ₹20</small></span><span class="q">×${T.metro}</span></div>
      <div class="veg"><span class="e">🚆</span><span class="n">Local ticket<small>Avir Nagar ⇄ Cyber City · ₹10</small></span><span class="q">×${T.rail}</span></div>
      <button class="pbtn" data-a="buy:metro">Buy metro token · ₹20</button><button class="pbtn d" data-a="buy:rail">Buy local ticket · ₹10</button><small style="opacity:.6">No ticket? The TC may fine you ₹100.</small>`;
  } else if (phoneView === 'bonus') {
    const today = new Date().toDateString(); const got = s.bonusDay === today;
    h = `${back}<h3>RozPay</h3><div class="wall">Balance<div>₹${s.money}</div></div><button class="pbtn g" data-a="claim" ${got ? 'disabled style="opacity:.5"' : ''}>${got ? 'Daily ₹200 claimed ✓' : 'Claim daily ₹200'}</button>
      <small style="opacity:.6">Missions also pay: each RozCoin = ₹20.</small>`;
  }
  pscr.innerHTML = h;
}
pscr.addEventListener('click', (e) => {
  e.stopPropagation(); const a = e.target.closest('[data-a]')?.dataset.a; if (!a) return; SND.tone?.([660], 0.05, 'sine', 0.03);
  if (a === 'close') { phoneEl.classList.remove('open'); return; }
  if (['home', 'roz', 'ride', 'bag', 'food', 'bonus', 'tix', 'tube', 'tasks', 'trophy'].includes(a)) phoneView = a;
  else if (a === 'rec') toggleRec();
  else if (a === 'claimd') { CAR.claimDaily(); SND.coin(); }
  else if (a.startsWith('buy:')) buyTicket(a.slice(4));
  else if (a.startsWith('plus:')) { const k = a.slice(5); cart[k] = Math.min(9, (cart[k] || 0) + 1); }
  else if (a.startsWith('minus:')) { const k = a.slice(6); cart[k] = Math.max(0, (cart[k] || 0) - 1); }
  else if (a === 'order') { const err = LIFE.order(Object.entries(cart).filter(([, q]) => q > 0)); if (err) MIS.toast(`⚠️ ${err}`); else { for (const k in cart) delete cart[k]; phoneView = 'home'; } }
  else if (a.startsWith('book:')) { const err = LIFE.bookRide(a.slice(5)); if (err) MIS.toast(`⚠️ ${err}`); else { phoneView = 'home'; phoneEl.classList.remove('open'); } }
  else if (a === 'claim') { LIFE.s.bonusDay = new Date().toDateString(); LIFE.money(200); SND.coin(); }
  renderPhone();
});
const togglePhone = () => { const o = !phoneEl.classList.contains('open'); phoneEl.classList.toggle('open', o); if (o) { phoneView = callCb ? phoneView : 'home'; renderPhone(); } $('menu').style.display = 'none'; };
tap('bphone', togglePhone);
addEventListener('keydown', (e) => { if (e.code === 'KeyP') togglePhone(); if (e.code === 'Escape') { phoneEl.classList.remove('open'); } if (callCb && e.code === 'KeyY') endCall(true); });
const LIFE = new Life({ scene, player, humans: HUM, npcT: NPC.T, sound: SND, toast: (m) => MIS.toast(m), ui: UI });
const coinPay = MIS.onCoin; MIS.onCoin = (n) => { LIFE.money(20 * (n || 1)); coinPay?.(n); };
UI.refresh(); statEl.addEventListener('click', (e) => { e.stopPropagation(); if (!phoneEl.classList.contains('open')) togglePhone(); phoneView = 'bag'; renderPhone(); });
// talking
let talkN = 0;
function startTalk(t) {
  const p = player.root.position; const T = makeTalk(p, (t.seed ?? 0) + talkN++, t.w ? t.w.fem : t.fem ?? (t.seed % 18) >= 9, t.place);
  if (t.w) { const w = t.w; w.talking = { x: p.x, z: p.z }; if (!w.paused) { w.walk.fadeOut(0.3); w.idle.reset().fadeIn(0.3).play(); } }
  player.mode = 'pose'; player.poseClip = 'TalkStand'; player.face = Math.atan2(t.x - p.x, t.z - p.z); LIFE.eatT = 0; CAR?.event('talk');
  $('tname').textContent = `${T.name}:`; $('tline').textContent = T.line; const fem = t.w ? t.w.fem : t.fem ?? (t.seed % 18) >= 9; VOX.say(T.line, fem ? 'f' : 'm');
  const R = $('treplies'); R.innerHTML = ''; for (const r of [...T.replies, 'Bye 👋']) { const b = document.createElement('button'); b.textContent = r; R.appendChild(b);
    b.addEventListener('click', (e) => { e.stopPropagation(); $('tname').textContent = 'Avir:'; $('tline').textContent = r; R.innerHTML = ''; VOX.say(r, 'a');
      setTimeout(() => { $('tname').textContent = `${T.name}:`; $('tline').textContent = r.startsWith('Bye') ? 'Chalo, milte hain! 👋' : ['😄 Haha, sahi hai!', 'Accha accha, theek hai!', 'Wah! Milte hain phir.', '🙏 Dhanyavaad bhai!'][talkN % 4]; VOX.say($('tline').textContent, fem ? 'f' : 'm'); }, 1500);
      setTimeout(() => endTalk(t), 3400); }); }
  talkEl.classList.add('show'); SND.tone?.([520, 780], 0.08, 'sine', 0.04);
}
function endTalk(t) { talkEl.classList.remove('show'); if (t.w) { t.w.talking = null; t.w.paused = true; t.w.pause = 0.6; } if (player.mode === 'pose') player.mode = 'walk'; }
function eat(label, price, gain) {
  if (LIFE.s.money < price) { MIS.toast(`💸 ₹${price} chahiye — RozPay app se daily ₹200 lo`); return; }
  LIFE.money(-price); LIFE.s.hunger = Math.min(100, LIFE.s.hunger + gain); LIFE.save(); UI.refresh();
  player.mode = 'pose'; player.poseClip = 'Eat'; LIFE.eatT = 4.2; SND.coin(); CAR?.event(price ? 'food' : 'meal'); MIS.toast(`😋 ${label}${price ? ` · ₹${price}` : ''} · hunger +${gain}`);
}
const vegCount = () => Object.values(LIFE.s.bag).reduce((a, b) => a + b, 0);
// v13: someone hands Avir a chai; he takes it (Receive) and drinks it (Eat), the glass empties, then back to walking
function chaiSequence(price, label, faceTo) {
  if (ACT.busy || player.mode !== 'walk') return;
  if (LIFE.s.money < price) { MIS.toast(`💸 ₹${price} chahiye — RozPay se daily ₹200`); return; }
  LIFE.money(-price); SND.coin(); CAR?.event('food');
  const p = player.root.position; const face = faceTo ? Math.atan2(faceTo.x - p.x, faceTo.z - p.z) : player.face;
  let cup = null; const tea = () => cup && cup.getObjectByName('tea');
  ACT.run({ dur: 5.4, clip: 'Receive', face,
    steps: [{ t: 0.95, fn: (A) => { cup = makeChaiCup(); A.grab(cup, [0.03, 0.0, 0.05], [0, 0, 0.2], 1); SND.tone?.([660, 880], 0.12, 'sine', 0.04); } }],
    clipAt: [[1.7, 'Eat']],
    tick: (t) => { const T = tea(); if (T && t > 2.0) { const k = Math.max(0.05, 1 - (t - 2.0) / 2.8); T.scale.y = k; T.position.y = -0.008 - (1 - k) * 0.025; } },
    done: () => { LIFE.s.hunger = Math.min(100, LIFE.s.hunger + 12); LIFE.save(); UI.refresh(); MIS.toast(`☕ ${label} — garam garam! hunger +12`); } });
  MIS.toast('☕ Chai le lo bhaiya…');
}
// v13: cook at the hob — a pan with flame + steam, Avir stirs, then the sabzi is ready to eat
function cookSequence(hobPos) {
  if (ACT.busy || player.mode !== 'walk') return;
  if (vegCount() < 2) { MIS.toast('🥬 Fridge khaali! Order sabzi on 📱 → RozBazaar'); return; }
  let n = 2; for (const k of Object.keys(LIFE.s.bag)) while (n && LIFE.s.bag[k] > 0) { LIFE.s.bag[k]--; n--; } LIFE.save(); UI.refresh();
  const p = player.root.position; const face = Math.atan2(hobPos.x - p.x, hobPos.z - p.z);
  const pan = makePan(scene); pan.position.set(hobPos.x, hobPos.y + 0.02, hobPos.z); ACT.addExtra(pan); CAR?.event('cook');
  let ladle = null;
  ACT.run({ dur: 8.4, clip: 'Receive', face,
    steps: [{ t: 0.3, fn: (A) => { ladle = makeLadle(); A.grab(ladle, [0.04, 0, 0.05], [0, 0.3, 0], 1); SND.tone?.([220, 330], 0.2, 'sawtooth', 0.02); } },
            { t: 7.6, fn: (A) => { const f = pan.userData.food; if (f) f.material.color.setHex(0x7a3b16); } }],
    tick: (t, dt) => { tickPan(pan, t, dt); if (ladle) { ladle.rotation.y = 0.3 + Math.sin(t * 5) * 0.5; ladle.position.z = 0.05 + Math.sin(t * 5) * 0.02; } if (t > 3 && Math.floor(t * 2) % 4 === 0) SND.tone?.([180], 0.03, 'square', 0.006); },
    done: () => { LIFE.s.cooked = (LIFE.s.cooked || 0) + 1; LIFE.save(); MIS.toast('🍲 Sabzi ready! Eat it at the counter'); SND.fanfare?.(); UI.refresh(); } });
  MIS.toast('🍳 Tadka lag raha hai…');
}
function takeOver(v) {      // a stopped traffic car or auto becomes drivable: the driver hops out and Avir takes the wheel
  NPC.vehicles.splice(NPC.vehicles.indexOf(v), 1); const m = v.mesh; const g = new THREE.Group(); g.position.copy(m.position); g.rotation.y = m.rotation.y - Math.PI / 2;
  scene.add(g); m.position.set(0, 0, 0); m.rotation.set(0, Math.PI / 2, 0); g.add(m); const kind = v.half < 2 ? 'Auto' : 'Hatch'; const c = garage.add(kind, g);
  car = c; player.mode = 'car'; document.body.classList.add('driving'); MIS.toast(`🚗 “Bhaiya, ek chakkar laga ke aata hoon!” — you borrowed ${kind === 'Auto' ? 'an auto' : 'this car'}`);
}
// ---------------- v7: tickets, metro cab, LED board, bubbles, minimap, first person
LIFE.s.tickets = LIFE.s.tickets || { metro: 0, rail: 0 };
const NAMES_ = { metro: ['AVIR METRO · TOKEN', 'Avir Chowk ⇄ Cyber City', 20], rail: ['AVIR RAILWAYS · 2nd CLASS', 'Avir Nagar ⇄ Cyber City', 10] };
function showTicket(kind) { const [k, r, pr] = NAMES_[kind]; $('tkind').textContent = k; $('troute').textContent = r; $('tprice').textContent = `₹${pr}`; $('tno').textContent = `No. ${String(1000 + ((Math.random() * 8999) | 0))}`;
  const el = $('ticket'); el.classList.add('show'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('show'), 2600); }
function buyTicket(kind) { const pr = NAMES_[kind][2]; if (LIFE.s.money < pr) { MIS.toast('💸 Paise kam hain — RozPay se ₹200 lo'); return; } LIFE.money(-pr); LIFE.s.tickets[kind]++; LIFE.save(); SND.coin(); showTicket(kind); }
function checkTicket(kind) {
  if (!kind) return; const T = LIFE.s.tickets;
  if (T[kind] > 0) { T[kind]--; LIFE.save(); setTimeout(() => MIS.toast(kind === 'metro' ? '🎫 Token tapped — beep! ✅' : '🎫 Ticket checked ✅'), 1400); return; }
  if (Math.random() < 0.45) { LIFE.money(-100); setTimeout(() => { MIS.toast('🧾 TC: “Bina ticket? ₹100 fine!” — buy at the counter or 📱 Tickets'); SND.tone?.([300, 200], 0.25, 'square', 0.04); }, 1600); }
  else setTimeout(() => MIS.toast('⚠️ Bina ticket travel… TC se bachke! 👀'), 1600);
}
function enterCab(st) {
  if (!st) st = W.trains.find((t) => t.k === 'MT'); if (!st) return;
  player.inTrain = { st, along: 0.45, lat: 0, car: 0 }; player.riding = player.inTrain; player.mode = 'cab'; player.trainSit = false; st.driver = { throttle: 0 };
  const f = st.fwd; player.yaw = Math.atan2(-f.x, -f.z); player.pitch = 0.04; document.body.classList.add('cab', 'driving');
  CAR.event('metro_drive'); MIS.toast(`🚇 You are driving Metro A1! ${isTouch ? 'GAS / BRAKE' : 'W = power · S = brake'} — stop on the green mark`); $('menu').style.display = 'none';
}
function endCab() { const st = player.inTrain?.st; if (st) st.driver = null; ATM.headlight = null; document.body.classList.remove('cab', 'driving'); player.mode = 'train'; if (player.inTrain) { player.inTrain.along = -3.2; player.inTrain.lat = 0; } }
tap('bdrive', () => { if (player.mode === 'car') leaveMode(); if (player.mode === 'cab') return; enterCab(); });
const setFP = (v) => { player.fp = v; $('bfp').classList.toggle('on', v); };
tap('bfp', () => setFP(!player.fp)); addEventListener('keydown', (e) => { if (e.code === 'KeyV') setFP(!player.fp); });
const BUB = new Bubbles($('bubs'), camera); const MINI = new Minimap($('mini'), [['🏡', W.markers.AREA_Avir_Villa], ['🚉', W.markers.AREA_Avir_Nagar_Station], ['Ⓜ️', W.markers.AREA_Avir_Chowk_Metro],
  ['Ⓜ️', W.markers.AREA_Cyber_City_Metro], ['🏢', W.markers.AREA_co_roz], ['☕', W.markers.AREA_shop_4], ['🚉', W.markers.AREA_Cyber_City_Halt]]);
let ledKey = '', annNext = '';
function updateLED() {
  const t = player.inTrain; const led = $('led'); if (!t) { led.classList.remove('show'); return; }
  const st = t.st, s = st.s; const name = s.names?.[st.next]; let txt;
  if (st.phase === 'dwell') txt = `यह ${name || 'Avir Nagar'} है  ✦  This is ${name || 'Avir Nagar'}  ✦  Darwaze baayin taraf khulenge  ✦  Please mind the gap`;
  else if (name !== undefined) { const d = Math.max(0, st.stops[st.next] - st.along);
    txt = `अगला स्टेशन ${name}  ✦  Next station: ${name} · ${Math.round(d / 50) * 50} m  ✦  ${s.ride === 'metro' ? 'Metro A1 · Avir Chowk – Cyber City' : 'Avir Local · Slow'}`;
    const key = st.k + st.next + (st.looped ? 'L' : ''); if (d < 260 && annNext !== key) { annNext = key; MIS.toast(`🔔 Agla station: ${name} · Next station: ${name}`); SND.tone?.([660, 880, 1100], 0.22, 'sine', 0.05); } }
  else txt = 'Avir Railways  ✦  Happy journey!';
  if (txt !== ledKey) { ledKey = txt; $('ledt').textContent = txt; } led.classList.add('show');
}
function updateCab() {
  const st = player.inTrain.st; st.driver.throttle = player.carInput().throttle; ATM.headlight = st.o.position.clone().addScaledVector(st.fwd, 9).add(new THREE.Vector3(0, 2.6, 0)); const kmh = Math.round(st.v * 3.6); $('gkmh').textContent = kmh;
  $('gauge').style.background = `conic-gradient(from 225deg, ${kmh > 70 ? '#ff5a4f' : '#3fe07a'} ${Math.min(270, kmh / 90 * 270)}deg, #2b2f38 0 270deg, transparent 0)`;
  const tgt = st.stops[st.next]; const name = st.s.names?.[st.next];
  if (st.phase === 'dwell') { $('cabn').textContent = `At ${st.s.names?.[st.next] ?? ''}`; $('cabd').textContent = st.t > 4 ? 'Doors closed — press GAS to depart' : 'Doors open…'; $('stopu').style.left = '50%'; }
  else if (tgt !== undefined) { const d = tgt - st.along; $('cabn').textContent = `Next: ${name}`; $('cabd').textContent = d > 0 ? `${Math.round(d)} m to the stop mark` : `${Math.round(-d)} m past the mark!`;
    $('stopu').style.left = `${Math.max(0, Math.min(98, 50 - d * 1.2))}%`; }
  if (st.msg) { const m = st.msg; st.msg = null;
    if (m.missed) { MIS.toast(`🚨 ${m.missed} chhoot gaya! Next station…`); }
    else { const e = m.err; const [txt, pay] = e < 1.5 ? ['🎯 Theek nishan! Perfect stop', 50] : e < 4 ? ['👍 Accha stop', 20] : [`😅 ${e.toFixed(1)} m door ruk gaye`, 5];
      LIFE.money(pay); MIS.toast(`${txt} at ${m.name} · +₹${pay}`); SND.coin(); if (e < 1.5) CAR.event('perfect_stop'); } }
}
// ---------------- v8 street look: roof tanks, wires, kerbs, vendor carts, cows, warm grade, photo mode
const LOOK = {
  tanks: roofTanks(scene, W.collider, [[13, -14, 34], ...Array.from({ length: 12 }, (_, i) => [-220 + i * 60, 150, 36]), [600, 12, 30]]),
  poles: streetWires(scene, [[-125, 2.5, 155, 2.5], [-125, 8.7, 155, 8.7], [175, 2.5, 465, 2.5], [175, 8.7, 465, 8.7], [636.2, 16, 636.2, 130], [643.8, 16, 643.8, 130], [-104.6, 14, -104.6, 136]]),
  kerbs: kerbs(scene, [[-130, 3.65, 820, 3.65], [-130, 7.55, 820, 7.55], [637.85, 9, 637.85, 134], [642.15, 9, 642.15, 134], [-104.15, 9, -104.15, 140], [-95.85, 9, -95.85, 140]],
    [[19, 3.65, 7], [-100, 7.55, 6.5], [640, 7.55, 5.5], [-100, 3.65, 2], [247, 7.55, 9], [247, 3.65, 9]]),
};
vendorCarts(scene, [[29, 9.3, 0], [85, 2.0, Math.PI], [141, 9.3, 0], [-55, 2.0, Math.PI], [300, 9.3, 0], [634.4, 45, Math.PI / 2], [645.6, 78, -Math.PI / 2], [-106.5, 110, Math.PI / 2]]);
const COWS = new Cows(scene, [[-60, 9.6, -20, 9.6], [90, 1.6, 120, 1.6], [300, 9.6, 340, 9.6], [635.2, 40, 635.2, 70], [-106, 40, -106, 90], [200, 6.6, 232, 6.6], [520, 9.4, 560, 9.4]]);
const GRADE = 'saturate(1.3) contrast(1.08) sepia(0.1) brightness(1.03)'; renderer.domElement.style.filter = GRADE;
function photo() {
  const hud = document.querySelectorAll('.hud, #top, #mini, #mbtn, #bubs'); hud.forEach((e) => { e.dataset.vis = e.style.visibility; e.style.visibility = 'hidden'; });
  render(); const src = renderer.domElement; const c = document.createElement('canvas'); c.width = src.width; c.height = src.height; const g = c.getContext('2d');
  g.filter = GRADE; g.drawImage(src, 0, 0); g.filter = 'none';
  const fs = Math.round(c.height / 26); g.font = `900 ${fs}px system-ui`; g.textAlign = 'right'; g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(c.width - fs * 13.6, c.height - fs * 2.3, fs * 13.6, fs * 2.3);
  g.fillStyle = '#ffb347'; g.fillText('AVIR WORLD', c.width - fs * 0.6, c.height - fs * 1.05); g.font = `600 ${Math.round(fs * 0.5)}px system-ui`; g.fillStyle = '#fff'; g.fillText('Avir is an AI 3D creator · game footage', c.width - fs * 0.6, c.height - fs * 0.35);
  hud.forEach((e) => { e.style.visibility = e.dataset.vis || ''; });
  const a = document.createElement('a'); a.download = `avir-world-${Date.now()}.jpg`; a.href = c.toDataURL('image/jpeg', 0.92); document.body.appendChild(a); a.click(); a.remove();
  const fl = $('flash'); fl.style.opacity = 1; setTimeout(() => (fl.style.opacity = 0), 120); SND.tone?.([1200], 0.05, 'square', 0.03); MIS.toast('📸 Photo saved!');
  return c;
}
tap('bphoto', photo); addEventListener('keydown', (e) => { if (e.code === 'KeyC') photo(); });
// ---------------- v10: enter every building, creator career, daily rewards
const CAR = new Career(LIFE, { toast: (m) => MIS.toast(m), sound: SND, refresh: () => UI.refresh() });
const INT = new Interiors(scene, HUM.statics);
const BDOORS = findDoors(W.buildings, W.collider);
const LIFTS = Object.entries(W.markers).filter(([k]) => /^AREA_co_/.test(k)).map(([k, p]) => ({ co: k.slice(8), p }));
let inside = null, lastMeal = -1e9, lastGol = -1e9, workT = 0;
function fade(cb) { if (params.has('shot')) { cb(); return; } const f = $('fade'); f.style.opacity = 1; setTimeout(() => { try { cb(); } catch (e) { console.error('fade cb', e.message, e.stack); } setTimeout(() => (f.style.opacity = 0), 120); }, 260); }
function enterBuilding(kind, seed, opts, back) {
  fade(() => {
    if (player.mode !== 'walk') leaveMode(); const cur = INT.enter(kind, seed, opts); inside = { ...cur, back };
    player.collider = cur.collider; player.teleport(cur.door.clone().add(new THREE.Vector3(0, 0.3, 1.0))); player.yaw = Math.PI; player.face = 0; player.pitch = 0.18; player.dist = Math.min(player.dist, 3.2);
    ATM.indoor = cur.lights.map(([p, c, i]) => [p, c, i]); SND.tone?.([660, 523], 0.25, 'sine', 0.05);
    const greet = { aunty: 'Arre beta, aao aao! 🙏', uncle: 'Avir! Baitho baitho', cousin: 'Bhaiya! Selfie? 🤳', reception: `Welcome to ${cur.info.name || ''}!`, boss: 'Ah Avir, perfect timing!', staff: 'Hi Avir! 👋' };
    cur.people.slice(0, 2).forEach((pp, i) => setTimeout(() => { if (!pp.obj) return; BUB.say(pp.obj, greet[pp.line] || 'Namaste!', 3.2); VOX.say('', `greet_${pp.line}`); }, 400 + i * 1600));
    if (kind === 'office') { CAR.event('office', cur.info.name); MIS.toast(`🏢 ${cur.info.name} · ${opts.co === 'unf' ? 'Avir’s creator studio is on this floor 🎥' : 'sit at a free desk to work a shift (₹)'}`); }
    else { CAR.event('house'); MIS.toast(kind === 'home' ? '🏠 Ghar mein swagat! Sofa pe TV, dining pe khana, bed pe aaram' : '🏢 A city flat — say hello to the family'); }
  });
}
function exitBuilding() {
  if (!inside) return; const back = inside.back;
  if (back.kind) { ENT.open(back, true); setTimeout(() => ENT.open(back, false), 1600); }
  fade(() => { INT.exit(); inside = null; player.collider = W.collider; ATM.indoor = null; player.mode = 'walk'; player.trainSit = false; player.workSeat = false;
    player.teleport(back.p.clone().add(back.out.clone().multiplyScalar(1.2)).add(new THREE.Vector3(0, 0.3, 0))); player.yaw = Math.atan2(-back.out.x, -back.out.z) + Math.PI; });
}
function insideAction(p) {
  const I = inside; if (!I) return null;
  if (player.mode === 'sit') return ['Stand up', 'E · Stand up', () => { player.mode = 'walk'; player.workSeat = false; player.root.position.addScaledVector(new THREE.Vector3(Math.sin(player.face), 0, Math.cos(player.face)), 0.6); }];
  if (player.mode !== 'walk') return null;
  if (I.door.distanceTo(p) < 1.6) return ['Go out', 'E · Go outside', exitBuilding];
  for (const st of I.seats) if (st.p.distanceTo(p.clone().add(new THREE.Vector3(0, 0.42, 0))) < 1.1) return [st.work ? 'Work' : 'Sit', st.work ? 'E · Work a shift at this desk (₹)' : 'E · Sit and watch TV', () => {
    player.mode = 'sit'; player.face = st.yaw; player.root.position.copy(st.p); player.sitDrop = -0.47; player.sitBack = 0.06; player.yaw = st.yaw + 0.5; player.pitch = 0.15; player.workSeat = !!st.work; workT = 0;
    if (st.work) MIS.toast('💻 Working… every few seconds earns ₹60'); }];
  const S = I.spots;
  if (S.dine && S.dine.distanceTo(p) < 1.6) return ['Eat', 'E · Eat with the family', () => { if (performance.now() - lastMeal < 120000) { MIS.toast('😄 Aunty: “Abhi toh khaya tha beta!”'); return; } lastMeal = performance.now(); eat('Aunty ke haath ka khana — dal, chawal, roti', 0, 45); }];
  if (S.stove && S.stove.distanceTo(p) < 1.6) return ['Chai', 'E · Make & drink adrak chai', () => chaiSequence(0, 'Adrak wali chai', S.stove)];
  if (S.fridge && S.fridge.distanceTo(p) < 1.5) return ['Snack', 'E · Grab a snack from the fridge', () => eat('Thandi lassi 🥛', 0, 10)];
  if (S.bed && S.bed.distanceTo(p) < 1.8) return ['Sleep', 'E · Sleep till morning', () => fade(() => { ATM.time = 7.0; LIFE.s.hunger = Math.max(10, LIFE.s.hunger - 15); LIFE.save(); CAR.xp(20); MIS.toast('🌅 Good morning! Game saved'); })];
  if (S.coffee && S.coffee.distanceTo(p) < 1.6) return ['Coffee', 'E · Coffee from the machine', () => eat('Cappuccino ☕', 0, 8)];
  if (S.studio && S.studio.distanceTo(p) < 2.2) return ['Shoot', CAR.rec ? 'E · Film a studio segment' : 'E · Start recording in the studio', () => { if (!CAR.rec) toggleRec(); CAR.event('studio'); MIS.toast('🎬 Lights, camera… action! Studio segment recorded'); }];
  for (const pp of I.people) if (pp.w.distanceTo(p) < 1.6) return ['Talk', 'E · Talk', () => startTalk({ x: pp.w.x, z: pp.w.z, seed: pp.k + I.seed, fem: pp.k >= 9, place: I.kind === 'office' ? 'office' : 'home' })];
  return 'none';
}
function outsideBuildingAction(p) {
  for (const d of BDOORS) if (Math.hypot(d.p.x - p.x, d.p.z - p.z) < 1.8 && Math.abs(d.p.y - p.y) < 1.6) return ['Enter', `E · Knock and enter the ${d.name}`, () => { SND.tone?.([880, 660], 0.3, 'sine', 0.05); ENT.open(d); const go = () => enterBuilding(d.kind, d.seed, {}, d); if (params.has('shot')) go(); else setTimeout(go, 520); }];
  for (const L of LIFTS) if (L.p.distanceTo(p) < 6) return ['Lift', 'E · Take the lift to the office floor', () => enterBuilding('office', 7 + L.co.length, { co: L.co }, { p: L.p.clone(), out: new THREE.Vector3(0, 0, 1) })];
  return null;
}
// recording
function toggleRec() {
  if (!CAR.rec) { if (!CAR.canRecord()) { MIS.toast('⚠️ This browser can’t record video'); return; } CAR.startRec(renderer.domElement, SND.ctx, SND.master); document.body.classList.add('rec'); recT = 0; MIS.toast('🔴 Recording… do something fun! Tap 🎥 again to stop'); return; }
  document.body.classList.remove('rec'); const r = CAR.stopRec(); if (!r) return;
  MIS.toast(`▶️ Uploaded to AvirTube: “${r.video.title}”`); SND.fanfare();
  r.blob.then((b) => { if (!b || !b.size || params.has('shot')) return; const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `avir-world-vlog-${r.video.id}.${r.ext}`; document.body.appendChild(a); a.click(); a.remove(); });
  renderPhone();
}
let recT = 0;
tap('brec', toggleRec); addEventListener('keydown', (e) => { if (e.code === 'KeyR') toggleRec(); });
// daily login reward
{ const d = CAR.daily(); if (d) setTimeout(() => { $('dtitle').textContent = `🔥 Day ${d.streak} streak!`; $('dbody').innerHTML = `Today’s reward: <b>₹${d.reward}</b><br><small>Come back tomorrow for ₹${[100, 150, 200, 300, 400, 600, 1000][Math.min(6, d.streak)]}</small><br><br>` + d.tasks.map((t) => `⬜ ${t.label}`).join('<br>');
  $('daily').classList.add('show'); }, params.has('shot') ? 0 : 1500); }
tap('dclaim', () => { CAR.claimDaily(); SND.coin(); $('daily').classList.remove('show'); UI.refresh(); });
// continue where you left off
if (LIFE.s.pos && !params.has('shot')) { player.teleport(new THREE.Vector3(...LIFE.s.pos)); setTimeout(() => MIS.toast('👋 Welcome back, Avir! Continuing where you left off'), 1800); }
let saveT = 0;
// ---------------- v11: entrances, grass, platform + station + coach lights at night, crowded coaches, city bus
const ENT = new Entrances(scene, BDOORS, HUM.statics);
const GRASS = new Grass(scene, W.grassMeshes, isTouch ? 1400 : 4200, W.collider);
const SHED = shedLights(scene, W.sheds);
ATM.lamps = [...W.lamps, ...SHED.pts, ...W.haltLamps];   // door lamps stay glowing bulbs (a real light 2 m from a white wall blows it out) ATM.metroLamps = W.metroLamps;
const CROWD_T = crowdTrains(W.trains, HUM.statics, isTouch);
const BUS = NPC.T.NPC_Bus ? new Bus(scene, NPC.T.NPC_Bus) : null;
const nightMats = []; scene.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) if (m?.userData?.nightGlow && /^(NeighbourWindow|NeighbourGlass|glassDark)/.test(m.name) && m.emissive && !nightMats.includes(m)) { m.emissive.setHex(0xffd9a0); nightMats.push(m); } });
if (ATM.emissive) ATM.emissive = ATM.emissive.filter(([m]) => !nightMats.includes(m));   // their night glow is set here, gently, not multiplied from Blender's value
let onBus = false;
console.log('v11 stats', JSON.stringify({ doors: BDOORS.length, shedLights: SHED.pts.length, metroLamps: W.metroLamps.length, grassMeshes: W.grassMeshes.length, trainCrowd: CROWD_T, nightMats: nightMats.length }));
setP(1, 'Ready'); console.log('world stats', JSON.stringify({ ...W.stats, look: LOOK, crowd: HUM.nInst, walkers: HUM.walkers.length, cars: garage.cars.length, doors: DOORS.length, benches: benches.length }));

const load = $('load'), play = $('play');
const start = () => { load.style.opacity = 0; setTimeout(() => load.remove(), 700); SND.start(); };
if (params.has('shot')) start(); else { play.style.display = 'block'; bar.parentElement.style.display = 'none'; play.onclick = start; }

// ---------------- modes: walk / sit / train / car
let car = null; const orbit = 0;
function leaveMode() {
  if (player.mode === 'car' && car) { const f = garage.forward(car), lat = new THREE.Vector3(-f.z, 0, f.x); player.teleport(car.holder.position.clone().addScaledVector(lat, -(car.s.half + 0.9)).add(new THREE.Vector3(0, 0.3, 0))); car = null; document.body.classList.remove('driving'); }
  if (player.mode === 'cab') { endCab(); return; }
  player.bike = false; player.trainSit = false;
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
  player.root.position.copy(st.o.position).addScaledVector(st.fwd, t.along).addScaledVector(left, t.lat); player.root.position.y = st.o.position.y + (st.s.ride === 'metro' ? 1.12 : 0.94) + (player.trainSit ? 0.45 : 0); }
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
      player.riding = player.inTrain; player.mode = 'train'; SND.coin(); checkTicket(st.s.ride); CAR.event('train'); MIS.toast(st.s.ride === 'metro' ? '🚇 In Metro A1 — step out at the next station' : '🚆 In the Avir Local — hold on at the door!'); return true;
    }
  }
  return false;
}
// ---------------- context action (E / big yellow button)
const actEl = $('bact'), promptEl = $('prompt');
function findAction() {
  const p = player.root.position;
  if (inside) { const a = insideAction(p); return a === 'none' ? null : a; }
  if (player.mode === 'cab') { const st = player.inTrain.st; return Math.abs(st.v) < 0.3 ? ['Leave cab', 'E · Leave the driver’s cab', endCab] : null; }
  if (player.mode === 'sit' && player.trainSit) return ['Stand up', 'E · Stand up', () => { player.trainSit = false; player.mode = 'train'; player.inTrain.lat *= 0.35; }];
  if (player.mode === 'car') return Math.abs(car.v) < 2.5 ? ['Get out', car.s.bike ? 'E · Get off the bike' : 'E · Get out of the car', leaveMode] : null;
  if (player.mode === 'sit' && !player.trainSit) return ['Stand up', 'E · Stand up', () => { player.mode = 'walk'; player.root.position.addScaledVector(new THREE.Vector3(Math.sin(player.face), 0, Math.cos(player.face)), 0.55); }];
  if (player.mode === 'train') {
    const t = player.inTrain, st = t.st;
    if (st.k === 'MT' && t.along > -7) return ['Drive', 'E · Drive Metro A1 (driver’s cab)', () => enterCab(st)];
    return ['Sit', 'E · Sit on a seat', () => { const left = new THREE.Vector3(-st.fwd.z, 0, st.fwd.x); const sg = Math.sign(t.lat) || 1; t.lat = sg * (st.s.half - 0.55);
      const a = left.clone().multiplyScalar(-sg); player.trainSit = true; player.mode = 'sit'; player.face = Math.atan2(a.x, a.z); player.sitDrop = -0.47; player.sitBack = 0.06;
      player.yaw = player.face + 0.55; player.pitch = 0.12; }];
  }
  if (onBus) return BUS.stopped ? ['Get off', `E · Get off at ${BUS.stopName}`, () => { onBus = false; player.mode = 'walk'; const d = BUS.door(); player.teleport(new THREE.Vector3(d.x, 0.3, d.z < 5 ? 1.1 : 10.1)); player.yaw = d.z < 5 ? Math.PI : 0; player.pitch = 0.15; MIS.toast(`🚌 ${BUS.stopName}`); }] : null;
  if (player.mode === 'pose' || player.mode === 'passenger') return null;
  if (BUS && BUS.stopped && player.mode === 'walk' && BUS.door().distanceTo(p.clone().setY(0)) < 3.2) return ['Board', 'E · Board AVIR BUS 1 (₹10)', () => {
    if (LIFE.s.money < 10) { MIS.toast('💸 ₹10 chahiye'); return; } LIFE.money(-10); onBus = true; player.mode = 'passenger'; CAR.event('bus'); SND.coin(); MIS.toast('🚌 AVIR BUS 1 · Villa ⇄ Avir Chowk ⇄ RozBazaar ⇄ Cyber City — get off at any stop'); }];
  const R = LIFE.ride; if (R && R.state === 'waiting' && R.auto.position.distanceTo(p) < 3.2) return ['Sit', 'E · Sit in the auto', () => { LIFE.sitInAuto(); CAR.event('auto'); }];
  const hob = W.markers.OBJ_Hob, isl = W.markers.OBJ_IslandTop;
  if (hob && hob.distanceTo(p) < 2.2 && !ACT.busy) return ['Cook', vegCount() >= 2 ? 'E · Cook sabzi (full animation)' : 'E · Cook (need 2 sabzi — 📱 RozBazaar)', () => cookSequence(hob)];
  if (isl && isl.distanceTo(p) < 2.6 && LIFE.s.cooked > 0) return ['Eat', 'E · Eat ghar ka khana', () => { LIFE.s.cooked--; eat('Ghar ka khana — sabzi roti', 0, 55); }];
  const c = garage.nearest(p, 2.2);
  if (c) return ['Drive', `E · Drive ${c.label}`, () => { car = c; player.mode = 'car'; CAR.event(c.s.bike ? 'bike' : 'car'); document.body.classList.add('driving'); MIS.toast(`🚗 ${c.label} — ${isTouch ? 'joystick steers · GAS / BRAKE' : 'W/S throttle · A/D steer · Space handbrake'}`); }];
  for (const v of NPC.vehicles) if (v.half < 4 && Math.abs(v.v) < 0.6 && v.mesh.position.distanceTo(p) < v.half + 1.4) return ['Drive', 'E · Borrow this car', () => takeOver(v)];
  { const b = player.mode === 'walk' ? outsideBuildingAction(p) : null; if (b) return b; }
  for (const d of DOORS) if (d.center.distanceTo(p) < 3.6) return [d.target ? 'Close' : 'Open', `E · ${d.target ? 'Close' : 'Open'} the ${d.name}`, () => { d.target = d.target ? 0 : 1; SND.tone([330], 0.15, 'triangle', 0.05); }];
  for (const b of benches) if (b.p.distanceTo(p.clone().add(new THREE.Vector3(0, 0.45, 0))) < 1.3) return ['Sit', 'E · Sit on the bench', () => {
    player.mode = 'sit'; player.face = b.yaw; player.root.position.set(b.p.x, b.p.y, b.p.z); player.sitDrop = -0.47; player.sitBack = 0.06; player.yaw = b.yaw + 0.5; player.pitch = 0.12; }];
  for (const [m, [n, msg]] of Object.entries(SHOPS)) { const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < 3.8 && Math.abs(q.y - p.y) < 3) {
    if (FOOD[m]) { const [fl, pr, g] = FOOD[m]; return ['Eat', `E · ${fl} — ₹${pr}`, () => eat(fl, pr, g)]; }
    if (m === 'AREA_shop_4' || m === 'AREA_chai_station') return ['Chai', `E · Cutting chai at ${n} — ₹10`, () => chaiSequence(10, 'Cutting chai', q)];   // the vendor hands Avir a glass; he drinks it
    const pr = +((msg.match(/₹(\d+)/) || [])[1] || 0); return ['Buy', `E · Buy at ${n}`, () => { if (LIFE.s.money < pr) { MIS.toast('💸 Paise kam hain'); return; } LIFE.money(-pr); SND.coin(); MIS.toast(msg); }]; } }
  { let best = null, bd = 2.1;      // talk to a walker or someone standing in the crowd
    for (const w of HUM.walkers) { if (!w.obj.visible) continue; const d = w.obj.position.distanceTo(p); if (d < bd) { bd = d; best = { w, x: w.obj.position.x, z: w.obj.position.z, seed: HUM.walkers.indexOf(w) }; } }
    if (!best) for (let i = 0; i < HUM.crowd.length; i++) { const c = HUM.crowd[i]; const d = Math.hypot(c[0] - p.x, c[2] - p.z); if (d < 1.7 && Math.abs(c[1] - p.y) < 1.5) { best = { x: c[0], z: c[2], seed: i }; break; } }
    if (best) return ['Talk', 'E · Talk', () => startTalk(best)]; }
  // metro concourse amenities at BOTH stations (Avir Chowk base x≈260, Cyber City base x≈620), concourse level ≈ -4.3
  if (p.y > -6.2 && p.y < -3.2) {
    for (const bx of [260, 620]) {
      const nr = (lx, z, r) => Math.hypot((bx + lx) - p.x, z - p.z) < r;
      if (nr(-12, 24.4, 3.4)) return ['Eat', 'E · Golgappe ₹30 🥘', () => { if (performance.now() - lastGol < 20000) { MIS.toast('🥛 Thoda ruk ja bhai, abhi toh khaya!'); return; } lastGol = performance.now(); eat('Golgappe — teekha-meetha paani! 🥘', 30, 30); }];
      if (nr(-40, 23.5, 3.6) || nr(-35, 22.5, 2.8)) return ['Scan', 'E · Put your bag through the X-ray scanner', () => { SND.tone?.([880, 1250], 0.16, 'sine', 0.04); setTimeout(() => SND.tone?.([700], 0.1, 'sine', 0.03), 300); MIS.toast('🧳 Bag scan: all clear ✅ — security pass, aage badho'); CAR.xp?.(5); }];
      if (nr(-24, 1.6, 2.8)) return ['Help', 'E · Ask at the help desk', () => { SND.tone?.([660, 880], 0.14, 'sine', 0.04); MIS.toast('🛈 Help desk: “Platform neeche hai — escalator se jao. Bahar jaana ho toh upar headhouse se.”'); }];
      if (nr(-20, -0.5, 3.2) || nr(-8, 0.5, 2.6) || nr(-4, 0.5, 2.6)) return ['Ticket', 'E · Buy a metro token ₹20 at the window', () => buyTicket('metro')];
    }
  }
  for (const [m, kind, r] of [['AREA_Avir_Chowk_Metro', 'metro', 14], ['AREA_Cyber_City_Metro', 'metro', 14], ['AREA_Avir_Nagar_Station', 'rail', 30], ['AREA_Cyber_City_Halt', 'rail', 20]]) {
    const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < r && Math.abs(q.y - p.y) < 8) return ['Ticket', `E · Buy a ${kind === 'metro' ? 'metro token ₹20' : 'local ticket ₹10'}`, () => buyTicket(kind)]; }
  return null;
}
function action() {
  const a = findAction(); const l = a ? a[0] : '';
  if (actEl.dataset.l !== l) { actEl.dataset.l = l; actEl.textContent = l; actEl.classList.toggle('show', !!a); }
  promptEl.style.display = a ? 'block' : 'none'; if (a) promptEl.textContent = a[1];
  if (player.actReq) { player.actReq = false; if (a) a[2](); }
}

// headless test hooks: ?shot=1 then window.__avir.step(seconds, {KeyW:true}) / teleport / act()
window.__avir = { VOX, player, W, NPC, HUM, garage, DOORS, LIFE, photo, COWS, CAR, INT, BDOORS, LIFTS, ENT, BUS, GRASS, ACT, SEA, enterSea, chaiSequence, cookSequence, makeBag, get onBus() { return onBus; }, enterBuilding, exitBuilding, toggleRec, get inside() { return inside; }, UI, startTalk, endCall, togglePhone, eat, enterCab, endCab, buyTicket, BUB, get ATM() { return ATM; }, get MIS() { return MIS; }, get car() { return car; },
  step: (sec, keys = {}) => { Object.assign(player.keys, keys); const n = Math.round(sec * 30); for (let i = 0; i < n; i++) frame(1 / 30, true); player.keys = {}; ATM.forceShadow = true; render(); },
  info: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, dpr: renderer.getPixelRatio() }),
  scene, camera, renderer, THREE, GLOBAL, render,
  teleport: (x, y, z, yaw) => { player.teleport(new THREE.Vector3(x, y, z)); if (yaw !== undefined) player.yaw = yaw; }, act: () => { player.actReq = true; } };
const areaEl = $('area'), trainEl = $('train'), fpsEl = $('fps'), honkEl = $('honk'), clockEl = $('clock'), kmh = $('kmh');
let lastArea = '', fpsT = 0, fpsN = 0;
const trainMeshes = []; for (const st of W.trains) st.o.traverse((o) => { if (o.isMesh) trainMeshes.push(o); });
const drawDist = isTouch ? 240 : 2000;
function frame(dt, headless = false) {
  dt = Math.min(dt, 0.05); exitCooldown = Math.max(0, exitCooldown - dt);
  const info = updateTrains(W.trains, dt);
  if (player.inTrain && (player.mode === 'train' || player.mode === 'cab' || player.trainSit)) placeInTrain();
  if (player.mode === 'cab') updateCab();
  if (player.mode === 'walk') tryEnterTrain();
  if (player.mode === 'car') {
    const r = garage.drive(car, dt, player.carInput(), NPC.vehicles); player.root.position.copy(car.holder.position);
    player.bike = !!car.s.bike; if (player.bike) { const f = garage.forward(car); player.face = Math.atan2(f.x, f.z); player.lean = car.lean || 0; player.bikeDrop = -0.24; }
    garage.chase(car, camera, dt, orbit); kmh.textContent = Math.round(Math.abs(r.speed) * 3.6);
    for (const d of DOORS) if (d.k === 'GateDrive' && d.center.distanceTo(car.holder.position) < 14) d.target = 1;   // gate opens for the car
    SND.engine?.(r.speed);
  }
  if (player.mode === 'train' && !player.fp && performance.now() - player.lastLook > 900) {     // inside a coach the camera looks down the aisle
    const f = player.inTrain.st.fwd; const want = Math.atan2(f.x, f.z) + (Math.cos(player.face - Math.atan2(f.x, f.z)) > 0 ? Math.PI : 0);
    let dy = want - player.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); player.yaw += dy * Math.min(1, dt * 3); player.pitch += (0.1 - player.pitch) * Math.min(1, dt * 3);
  }
  player.update(dt, { trainMove, autoFollow: isTouch || player.mode === 'passenger', camTargets: player.inTrain ? trainMeshes : [] });
  ACT.update(dt);
  if (inSea) { SEA.update(dt); if (player.mode === 'walk' && player.root.position.distanceTo(SEA.exit) < 3.2) leaveSea(); }
  if (player.mode === 'walk') { pushOutOfTrains(W.trains, player.root.position); garage.pushOut(player.root.position); }
  for (const d of DOORS) {      // doors animate, and block while closed
    d.open += Math.sign(d.target - d.open) * Math.min(Math.abs(d.target - d.open), dt * 0.8);
    if (d.kind === 'slide') d.o.position.set(d.p0.x + d.slide * d.open, d.p0.y, d.p0.z); else d.o.rotation.y = d.r0 - 1.75 * d.open;
    if (d.open < 0.85 && player.mode === 'walk') { const b = d.box.clone().expandByScalar(0.32), q = player.root.position;
      if (q.x > b.min.x && q.x < b.max.x && q.z > b.min.z && q.z < b.max.z && q.y < b.max.y) { const dz1 = q.z - b.min.z, dz2 = b.max.z - q.z; q.z = dz1 < dz2 ? b.min.z : b.max.z; } }
    if (d.open < 0.85 && player.mode === 'car' && car && d.box.clone().expandByScalar(1.2).containsPoint(car.holder.position.clone().setY(d.center.y))) car.v = -car.v * 0.3;
  }
  action();
  LIFE.update(dt, { running: player.keys?.ShiftLeft || player.run, receive: () => { CAR.event('delivery'); if (player.mode === 'walk') { player.mode = 'pose'; player.poseClip = 'Receive'; LIFE.eatT = 2.4; } }, handBag: () => ACT.holdProp(makeBag(), 2.6, [0.02, 0.0, 0.06], [0, 0, 0]) });
  if (ringT > 0) { ringT += dt; if (ringT % 1.2 < dt) SND.tone?.([880, 660], 0.18, 'sine', 0.06); if (ringT > 24) endCall(true); }
  { const t = trackText(); trackEl.textContent = t; trackEl.classList.toggle('show', !!t); }
  updateLED(); INT.update(dt, performance.now() / 1000); CAR.update(dt); GLOBAL.uTime.value += dt;
  const ng = ATM.night; ENT.update(dt, player.root.position, ng, inside ? [] : LIFTS.map((l) => ({ p: l.p }))); SHED.mat.emissiveIntensity = 0.3 + 2.6 * ng;
  for (const m of nightMats) m.emissiveIntensity = 0.45 * ng;
  if (!inside && !isTouch || !inside && fpsN % 2 === 0) GRASS.update(player.root.position);
  if (inside) for (const v of inside.views) v.color.setScalar(1 - 0.72 * ng);
  if (player.inTrain && !inside) { const t = player.inTrain, st = t.st; const fl = st.s.ride === 'metro' ? 1.12 : 0.94;    // coach ceiling lights around Avir
    ATM.trainLights = [-6, 0, 6, 12].map((k) => [st.o.localToWorld(new THREE.Vector3(t.along + k, fl + 2.3, 0)), 0xf4f8ff, 5 + 3 * ng]); } else ATM.trainLights = null;
  if (BUS) { BUS.update(dt); if (onBus) { player.root.position.copy(BUS.seat()); player.face = BUS.dir > 0 ? Math.PI / 2 : -Math.PI / 2; if (BUS.justStopped) MIS.toast(`🚏 ${BUS.stopName} — press E to get off`); } if (BUS.justStopped) BUS.justStopped = false; }
  if (inside && player.workSeat) { workT += dt; if (workT > 8) { workT = 0; LIFE.money(60); CAR.event('work'); const boss = inside.people.find((q) => q.line === 'boss'); if (boss?.obj && Math.random() < 0.5) BUB.say(boss.obj, ['Shabaash Avir! 👏', 'Great work!', 'Deadline met! 🎉'][(Math.random() * 3) | 0], 2.5); } }
  if (CAR.rec) { recT += dt; $('recp').textContent = `● REC ${Math.floor(recT / 60)}:${String(Math.floor(recT % 60)).padStart(2, '0')}`;
    if (ATM.night > 0.6 && !CAR.rec.ev.night) CAR.rec.ev.night = 1; if (ATM.rain > 0.5 && !CAR.rec.ev.rain) CAR.rec.ev.rain = 1;
    if (COWS.positions().some((q) => q.distanceTo(player.root.position) < 5) && !CAR.rec.ev.cow) CAR.event('cow'); }
  saveT += dt; if (saveT > 8 && !inside && player.mode === 'walk' && !params.has('shot')) { saveT = 0; LIFE.s.pos = player.root.position.toArray().map((v) => +v.toFixed(2)); LIFE.save(); }
  { const D = LIFE.delivery, R = LIFE.ride;
    if (D && D.state === 'walking' && D.rider && !D.said) { D.said = true; BUB.say(D.rider.obj, 'Aa gaya bhaiya! 🛺', 4); VOX.say('', 'rider_here'); }
    if (R && R.state === 'waiting' && !R.said) { R.said = true; BUB.say(R.auto, 'Kahan chalna hai, sahab? 🛺', 4, 2.2); VOX.say('', 'auto_where'); } }
  BUB.update(dt, { walkers: HUM.walkers, crowd: HUM.crowd, place: placeOf(player.root.position) });
  { const fc = car ? garage.forward(car) : null; const face = fc ? Math.atan2(fc.x, fc.z) : player.inTrain ? Math.atan2(player.inTrain.st.fwd.x, player.inTrain.st.fwd.z) : player.face;
    MINI.draw(player.root.position, face, [{ p: MIS.target, col: '#ffd23f', r: 5, e: '⭐', edge: true }, { p: LIFE.delivery?.auto.position, col: '#2fb35a', r: 5, e: '🛺', edge: true },
      { p: LIFE.ride?.auto.position, col: '#f5c518', r: 5, e: '🛺', edge: true }, ...garage.cars.filter((c) => c !== car).map((c) => ({ p: c.holder.position, col: '#6fa8ff', r: 3 })),
      ...W.trains.map((t) => ({ p: t.o.position, col: t.k === 'MT' ? '#b06bff' : '#ff7a59', r: 3 })), { p: BUS?.o.position, col: '#2f6fd6', r: 4, e: '🚌' }]); }
  if (!headless && phoneEl.classList.contains('open') && (fpsN % 30 === 0)) renderPhone();
  COWS.update(dt, player.mode === 'walk' ? player.root.position : new THREE.Vector3(1e5, 0, 1e5));
  NPC.obstacles = [LIFE.delivery?.auto.position, LIFE.ride?.auto.position, BUS?.o.position, ...COWS.positions()].filter(Boolean);
  const honk = updateNPC(NPC, dt, player) && !inside; honkEl.style.opacity = honk ? 1 : 0;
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
function render() { ATM.render(lastDt); if (CAR.rec) CAR.frame(renderer.domElement, GRADE); }
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  if (params.has('shot')) return;
  const dt = clock.getDelta(); lastDt = dt; frame(dt); render();
  fpsN++; fpsT += dt; if (fpsT > 1) { fpsEl.textContent = `${Math.round(fpsN / fpsT)} fps`; fpsN = 0; fpsT = 0; }
});
if (params.has('shot')) render();
window.__ready = true;

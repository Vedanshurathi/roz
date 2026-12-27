// Avir World — open world: Avir's villa society, Avir Nagar railway, Avir Chowk + Cyber City metro, the Cyber City district.
// Phase 3: post-processing, day/night, rain, sound, missions + RozCoins, quality presets.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from 'three-mesh-bvh';
import { makeTextures } from './textures.js';
import { loadWorld, updateTrains, trainLocal, pushOutOfTrains } from './world.js';
import { loadNPC, updateNPC } from './npc.js';
import { Player } from './player.js';
import { Atmosphere } from './atmosphere.js';
import { Sound } from './audio.js';
import { Missions } from './missions.js';

THREE.Mesh.prototype.raycast = acceleratedRaycast;
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
const params = new URLSearchParams(location.search);
const ASSETS = params.get('assets') || './assets';
const isTouch = matchMedia('(pointer: coarse)').matches; if (isTouch) document.body.classList.add('touch');

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: params.has('shot') });
renderer.setPixelRatio(Math.min(devicePixelRatio, isTouch ? 1.5 : 2)); renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xb9c8d8, 120, 650);
const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.1, 1500);
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); ATM?.resize(); });
let ATM = null;

// sky + sun + environment light
const sky = new Sky(); sky.scale.setScalar(4000); scene.add(sky);
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(48), THREE.MathUtils.degToRad(215));
Object.assign(sky.material.uniforms, {}); sky.material.uniforms.turbidity.value = 6; sky.material.uniforms.rayleigh.value = 1.4;
sky.material.uniforms.mieCoefficient.value = 0.004; sky.material.uniforms.mieDirectionalG.value = 0.85; sky.material.uniforms.sunPosition.value.copy(sunDir);
const pmrem = new THREE.PMREMGenerator(renderer); scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x4a4030, 0.9); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff1dc, 3.2); sun.castShadow = true; sun.shadow.mapSize.set(isTouch ? 1024 : 2048, isTouch ? 1024 : 2048);
const sc = sun.shadow.camera; sc.left = -45; sc.right = 45; sc.top = 45; sc.bottom = -45; sc.near = 1; sc.far = 260; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04;
scene.add(sun); scene.add(sun.target);

const bar = document.querySelector('#bar i'), lmsg = document.getElementById('lmsg');
const setP = (p, msg) => { bar.style.width = `${Math.round(p * 100)}%`; if (msg) lmsg.textContent = msg; };
makeTextures();
setP(0.02, 'Loading Avir’s world (villa, station, metro)…');
const W = await loadWorld(scene, `${ASSETS}/world.glb`, (p) => setP(0.05 + p * 0.7));
setP(0.78, 'Loading traffic and people…');
const NPC = await loadNPC(scene, `${ASSETS}/npc.glb`);
setP(0.84, 'Loading Avir…');
const player = new Player(scene, camera, W.collider); await player.load(`${ASSETS}/avir_game.glb`);
player.spawn = (W.markers.SPAWN || new THREE.Vector3(13, 0.2, 9.5)).clone().add(new THREE.Vector3(0, 0.3, 0)); player.teleport(player.spawn.clone());
player.bindInput(renderer.domElement);
const hot = window.claude?.hot;     // keep Avir's spot when a new version reloads the page
hot?.snapshot?.(() => ({ p: player.root.position.toArray(), yaw: player.yaw }));
hot?.ready?.((d) => { if (d && Array.isArray(d.p)) { player.teleport(new THREE.Vector3(...d.p)); if (typeof d.yaw === 'number') player.yaw = d.yaw; } });
const TRAVEL = { villa: player.spawn.clone(), rail: (W.markers.AREA_Avir_Nagar_Station || new THREE.Vector3()).clone().add(new THREE.Vector3(-30, 1.6, 0)),
                 metro: (W.markers.AREA_Avir_Chowk_Metro || new THREE.Vector3()).clone().add(new THREE.Vector3(4, 0.3, 0)),
                 cyber: (W.markers.AREA_Cyber_City || new THREE.Vector3(640, 0, 5.6)).clone().add(new THREE.Vector3(-150, 0.3, 0)) };
document.querySelectorAll('#travel button').forEach((b) => b.addEventListener('click', (e) => { player.teleport(TRAVEL[b.dataset.go].clone()); e.stopPropagation(); }));
const AREAS = [['AREA_co_roz', 'RozBazaar HQ', 'Lobby · Cyber City', 13], ['AREA_co_unf', 'Unfiltered Studios', 'Avir’s creator studio', 12],
               ['AREA_co_nova', 'Nova Bank', 'Lobby', 13], ['AREA_co_bai', 'Bharat AI Labs', 'Lobby', 12], ['AREA_co_sky', 'Skyline Infotech', 'Lobby', 14],
               ['AREA_co_ganga', 'Ganga Motors', 'EV showroom', 14],
               ...['Kirana Store', 'Mithai Ghar', 'Mobile Repair', 'Medical Store', 'Chai Tapri', 'Paan Corner', 'Saree House', 'Book Stall'].map((n, k) => [`AREA_shop_${k}`, n, 'Market street', 5]),
               ['AREA_Avir_Villa', 'Avir’s Villa', 'Green Meadows Society', 45], ['AREA_Avir_Nagar_Station', 'अविर नगर · Avir Nagar', 'Railway station', 110],
               ['AREA_Cyber_City_Metro', 'साइबर सिटी · Cyber City', 'Metro station', 26], ['AREA_Cyber_City_Halt', 'साइबर सिटी · Cyber City', 'Railway halt', 90],
               ['AREA_Avir_Chowk_Metro', 'अविर चौक · Avir Chowk', 'Metro station', 40], ['AREA_Cyber_City', 'Cyber City', 'Business district', 190]];
const savedQ = (() => { try { return localStorage.getItem('avirQuality'); } catch { return null; } })();
ATM = new Atmosphere({ renderer, scene, camera, sky, sun, hemi, quality: params.get('q') || savedQ || (isTouch ? 'fast' : 'med') });
ATM.lamps = W.lamps; ATM.collect(scene);
if (params.has('t')) ATM.time = +params.get('t'); if (params.has('rain')) { ATM.rainTarget = ATM.rain = 1; }
const SND = new Sound(); const MIS = new Missions(scene, W.markers, SND);
const qBtn = document.getElementById('bq'), tBtn = document.getElementById('bt'), rBtn = document.getElementById('br'), sBtn = document.getElementById('bs');
const qName = { fast: '⚡ Fast', med: '✨ HD', hd: '💎 Ultra' };
const setQ = (q) => { ATM.setQuality(q); qBtn.textContent = qName[q]; try { localStorage.setItem('avirQuality', q); } catch {} };
qBtn.textContent = qName[ATM.quality];
qBtn.onclick = (e) => { e.stopPropagation(); setQ({ fast: 'med', med: 'hd', hd: 'fast' }[ATM.quality]); };
tBtn.onclick = (e) => { e.stopPropagation(); ATM.time = (Math.floor(ATM.time / 6) * 6 + 6 + 0.5) % 24; };
rBtn.onclick = (e) => { e.stopPropagation(); ATM.rainTarget = ATM.rainTarget > 0 ? 0 : 1; rBtn.classList.toggle('on', ATM.rainTarget > 0); };
sBtn.onclick = (e) => { e.stopPropagation(); sBtn.textContent = SND.toggle() ? '🔊' : '🔇'; };
setP(1, 'Ready'); console.log('world stats', JSON.stringify(W.stats));

const load = document.getElementById('load'), play = document.getElementById('play');
const start = () => { load.style.opacity = 0; setTimeout(() => load.remove(), 700); SND.start(); };
if (params.has('shot')) start(); else { play.style.display = 'block'; bar.parentElement.style.display = 'none'; play.onclick = start; }

// headless test hooks: ?shot=1 then window.__avir.step(seconds, {KeyW:true}) / teleport
window.__avir = { player, W, NPC, get ATM() { return ATM; }, get MIS() { return MIS; }, step: (sec, keys = {}) => { Object.assign(player.keys, keys); const n = Math.round(sec * 30); for (let i = 0; i < n; i++) frame(1 / 30, true); player.keys = {}; render(); },
                  teleport: (x, y, z, yaw) => { player.teleport(new THREE.Vector3(x, y, z)); if (yaw !== undefined) player.yaw = yaw; } };
const areaEl = document.getElementById('area'), trainEl = document.getElementById('train'), fpsEl = document.getElementById('fps');
let lastArea = '', fpsT = 0, fpsN = 0;
const promptEl = document.getElementById('prompt'), honkEl = document.getElementById('honk');
const stopMarker = (st, name) => W.markers[`STOP_${st.k}_${name.replace(/ /g, '_')}`];
function ride(dt) {
  const p = player.root.position; let prompt = '';
  if (!player.riding) {
    for (const st of W.trains) {
      if (!st.s.ride || st.phase !== 'dwell') continue;
      const { along, lat } = trainLocal(st, p);
      if (along < -2 && along > -st.s.len + 2 && Math.abs(lat) < st.s.half + 3.2 && Math.abs(p.y - st.o.position.y - 1) < 2.2) {
        const nextName = st.s.names[st.next + 1] || st.s.names[0];
        prompt = `E · Board ${st.s.ride === 'metro' ? 'Metro A1' : 'Avir Local'} → ${nextName}`;
        if (player.actReq) {
          const side = Math.sign(lat) || 1; const door = st.s.ride === 'rail' ? side * (st.s.half + 0.12) : side * 0.4;   // local: in the open doorway
          let doorAlong = along;          // local: snap to the nearest real doorway (3 per 20 m coach, coaches every 20.6 m)
          if (st.s.ride === 'metro') { const c = Math.max(0, Math.min(3, Math.round((-along - 10.5) / 21.8))); doorAlong = -10.5 - c * 21.8 + 3.0; }   // mid-car, aisle camera stays inside
          if (st.s.ride === 'rail') { let best = 1e9; for (let c = 0; c * 20.6 < st.s.len; c++) for (let d = 0; d < 3; d++) { const a = -c * 20.6 - 16.6 + d * 6.6; if (Math.abs(a - along) < Math.abs(best - along)) best = a; } doorAlong = best; }
          player.riding = { st, along: doorAlong, lat: door, boarded: st.next };
          const out = new THREE.Vector3(-st.fwd.z * side, 0, st.fwd.x * side);
          player.rideFace = Math.atan2(out.x, out.z);
          const cam = st.s.ride === 'metro' ? st.fwd.clone().multiplyScalar(-1).addScaledVector(out, -0.25) : out.clone().multiplyScalar(0.8).addScaledVector(st.fwd, -0.6);
          player.yaw = Math.atan2(cam.x, cam.z); player.pitch = st.s.ride === 'metro' ? 0.12 : 0.22;   // metro: camera down the aisle, inside the car
        }
        break;
      }
    }
  } else {
    const r = player.riding, st = r.st; const left = new THREE.Vector3(-st.fwd.z, 0, st.fwd.x);
    p.copy(st.o.position).addScaledVector(st.fwd, r.along).addScaledVector(left, r.lat); p.y = st.o.position.y + (st.s.ride === 'rail' ? 0.9 : 1.1);
    if (st.phase === 'dwell' && st.next !== r.boarded) {
      const name = st.s.names[st.next]; prompt = `E · Get off at ${name}`;
      if (player.actReq) { player.riding = null; const m = stopMarker(st, name); if (m) player.teleport(m.clone().add(new THREE.Vector3(0, 0.3, 0))); }
    } else if (st.phase === 'dwell') prompt = `Boarded · next stop ${st.s.names[st.next + 1] || st.s.names[0]}`;
    // past the last stop the train loops round to its first station and Avir rides along
  }
  for (const st of W.trains) st.looped = false;
  player.actReq = false; promptEl.style.display = prompt ? 'block' : 'none'; if (prompt) promptEl.textContent = prompt;
}
function frame(dt, headless = false) {
  dt = Math.min(dt, 0.05); player.update(dt);
  const info = updateTrains(W.trains, dt); ride(dt);
  if (!player.riding) pushOutOfTrains(W.trains, player.root.position);
  const honk = updateNPC(NPC, dt, player); honkEl.style.opacity = honk ? 1 : 0;
  const p = player.root.position; const under = p.y < -3;
  ATM.update(dt, player, under); MIS.update(dt, player, W.trains);
  SND.update(dt, { under, rain: ATM.rain, honk, moving: !!player.riding });
  for (const st of W.trains) if (st.departed) { st.departed = false; const d = st.o.position.distanceTo(p); if (d < 260 && (st.k !== 'MT' || under)) SND.trainHorn(d); }
  clockEl.textContent = `${ATM.night > 0.5 ? '🌙' : '☀️'} ${ATM.clock()}${ATM.rain > 0.5 ? ' 🌧️' : ''}`;
  let area = null; for (const [m, n, s, r] of AREAS) { const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < r) { area = [n, s]; break; } }
  const key = area ? area[0] + area[1] : ''; if (key !== lastArea) { lastArea = key; if (area) { areaEl.querySelector('.n').textContent = area[0]; areaEl.querySelector('.s').textContent = area[1]; } areaEl.style.opacity = area ? 1 : 0; }
  if (!headless) trainEl.textContent = info.join('\n');
}
const clockEl = document.getElementById('clock');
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

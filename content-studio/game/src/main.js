// Avir World — Phase 1: open world with Avir's villa society, Avir Nagar railway station and Avir Chowk metro.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from 'three-mesh-bvh';
import { makeTextures } from './textures.js';
import { loadWorld, updateTrains } from './world.js';
import { Player } from './player.js';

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
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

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
setP(0.8, 'Loading Avir…');
const player = new Player(scene, camera, W.collider); await player.load(`${ASSETS}/avir_game.glb`);
player.spawn = (W.markers.SPAWN || new THREE.Vector3(13, 0.2, 9.5)).clone().add(new THREE.Vector3(0, 0.3, 0)); player.teleport(player.spawn.clone());
player.bindInput(renderer.domElement);
const hot = window.claude?.hot;     // keep Avir's spot when a new version reloads the page
hot?.snapshot?.(() => ({ p: player.root.position.toArray(), yaw: player.yaw }));
hot?.ready?.((d) => { if (d && Array.isArray(d.p)) { player.teleport(new THREE.Vector3(...d.p)); if (typeof d.yaw === 'number') player.yaw = d.yaw; } });
const TRAVEL = { villa: player.spawn.clone(), rail: (W.markers.AREA_Avir_Nagar_Station || new THREE.Vector3()).clone().add(new THREE.Vector3(-30, 1.6, 0)),
                 metro: (W.markers.AREA_Avir_Chowk_Metro || new THREE.Vector3()).clone().add(new THREE.Vector3(4, 0.3, 0)) };
document.querySelectorAll('#travel button').forEach((b) => b.addEventListener('click', (e) => { player.teleport(TRAVEL[b.dataset.go].clone()); e.stopPropagation(); }));
const AREAS = [['AREA_Avir_Villa', 'Avir’s Villa', 'Green Meadows Society', 45], ['AREA_Avir_Nagar_Station', 'अविर नगर · Avir Nagar', 'Railway station', 110],
               ['AREA_Avir_Chowk_Metro', 'अविर चौक · Avir Chowk', 'Metro station', 60]];
setP(1, 'Ready'); console.log('world stats', JSON.stringify(W.stats));

const load = document.getElementById('load'), play = document.getElementById('play');
const start = () => { load.style.opacity = 0; setTimeout(() => load.remove(), 700); };
if (params.has('shot')) start(); else { play.style.display = 'block'; bar.parentElement.style.display = 'none'; play.onclick = start; }

// headless test hooks: ?shot=1 then window.__avir.step(seconds, {KeyW:true}) / teleport
window.__avir = { player, W, step: (sec, keys = {}) => { Object.assign(player.keys, keys); const n = Math.round(sec * 30); for (let i = 0; i < n; i++) frame(1 / 30, true); player.keys = {}; render(); },
                  teleport: (x, y, z, yaw) => { player.teleport(new THREE.Vector3(x, y, z)); if (yaw !== undefined) player.yaw = yaw; } };
const areaEl = document.getElementById('area'), trainEl = document.getElementById('train'), fpsEl = document.getElementById('fps');
let lastArea = '', fpsT = 0, fpsN = 0;
function frame(dt, headless = false) {
  dt = Math.min(dt, 0.05); player.update(dt);
  const info = updateTrains(W.trains, dt);
  const p = player.root.position; sun.position.copy(p).addScaledVector(sunDir, 120); sun.target.position.copy(p);
  let area = null; for (const [m, n, s, r] of AREAS) { const q = W.markers[m]; if (q && Math.hypot(q.x - p.x, q.z - p.z) < r) { area = [n, s]; break; } }
  const key = area ? area[0] : ''; if (key !== lastArea) { lastArea = key; if (area) { areaEl.querySelector('.n').textContent = area[0]; areaEl.querySelector('.s').textContent = area[1]; } areaEl.style.opacity = area ? 1 : 0; }
  if (!headless) trainEl.textContent = info.join('\n');
  const under = p.y < -3; scene.fog.color.set(under ? 0x101216 : 0xb9c8d8); scene.fog.near = under ? 40 : 120; hemi.intensity = under ? 0.55 : 0.9;
}
function render() { renderer.render(scene, camera); }
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  if (params.has('shot')) return;
  const dt = clock.getDelta(); frame(dt); render();
  fpsN++; fpsT += dt; if (fpsT > 1) { fpsEl.textContent = `${Math.round(fpsN / fpsT)} fps`; fpsN = 0; fpsT = 0; }
});
if (params.has('shot')) render();
window.__ready = true;

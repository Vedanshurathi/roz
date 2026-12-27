// Phase 3 look: post-processing (ambient occlusion, bloom, SMAA), a day/night cycle (sun, moon, sky, stars, lit windows,
// street-lamp lights), rain with wet roads, and quality presets with automatic resolution scaling for phones.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { N8AOPass } from 'n8ao';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLOBAL } from './textures.js';

const C = (h) => new THREE.Color(h);
const WET = /^(asphalt|paving|pfTop|kerb|stairStone|fobDeck|pfTiles|ground)/;
export class Atmosphere {
  constructor({ renderer, scene, camera, sky, sun, hemi, quality }) {
    Object.assign(this, { renderer, scene, camera, sky, sun, hemi });
    this.time = 16.5; this.speed = 1 / 60;          // game hours per real second: one game hour per minute
    this.rain = 0; this.rainTarget = 0; this.night = 0; this.dpr = 1; this.fpsAvg = 60; this.tAdapt = 0;
    this.sunDir = new THREE.Vector3(); this.emissive = []; this.wet = []; this.lamps = [];
    this.lampLights = Array.from({ length: 6 }, () => { const l = new THREE.PointLight(0xffc98a, 0, 16, 2); scene.add(l); return l; });
    this.stars = this.makeStars(); this.drops = this.makeRain(); this.clouds = this.makeClouds();
    this.pmrem = new THREE.PMREMGenerator(renderer); this.envScene = new THREE.Scene(); this.envSky = new this.sky.constructor(); this.envSky.scale.setScalar(4000); this.envScene.add(this.envSky);
    this.setQuality(quality);
  }
  setQuality(q) {
    this.quality = q; const R = this.renderer; const touch = matchMedia('(pointer: coarse)').matches;
    // sharp first: phones render near their native resolution (MSAA on); the adaptive scaler never goes below 1.0
    this.maxDpr = { hd: Math.min(devicePixelRatio, 2), med: Math.min(devicePixelRatio, touch ? 1.75 : 1.75), fast: Math.min(devicePixelRatio, touch ? 1.6 : 1.25) }[q];
    this.minDpr = Math.min(this.maxDpr, touch ? 1.0 : 0.85); this.shadowEvery = q === 'fast' ? 3 : q === 'med' ? 2 : 1; this.frameN = 0;
    this.dpr = this.maxDpr; R.setPixelRatio(this.dpr);
    const sm = { hd: 4096, med: 2048, fast: touch ? 1024 : 2048 }[q]; const s = this.sun.shadow;
    if (s.mapSize.x !== sm) { s.mapSize.set(sm, sm); if (s.map) { s.map.dispose(); s.map = null; } }
    const ext = { hd: 60, med: 45, fast: 30 }[q]; Object.assign(s.camera, { left: -ext, right: ext, top: ext, bottom: -ext }); s.camera.updateProjectionMatrix();
    this.renderer.shadowMap.type = q === 'fast' ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
    this.buildComposer();
  }
  buildComposer() {
    const { renderer: R, scene, camera } = this; const w = innerWidth, h = innerHeight;
    if (this.composer) this.composer.dispose?.();
    if (this.quality === 'fast') { this.composer = null; return; }
    const rt = new THREE.WebGLRenderTarget(w * this.dpr, h * this.dpr, { type: THREE.HalfFloatType, samples: 0 });
    const c = new EffectComposer(R, rt); c.setPixelRatio(this.dpr); c.setSize(w, h);
    // ambient occlusion (N8AO, CC0): soft contact shadows in corners, under cars, people and furniture. It renders the scene itself.
    const ao = new N8AOPass(scene, camera, w * this.dpr, h * this.dpr);
    Object.assign(ao.configuration, { aoRadius: 1.6, distanceFalloff: 0.8, intensity: this.quality === 'hd' ? 3.2 : 2.6, halfRes: this.quality !== 'hd', aoSamples: this.quality === 'hd' ? 16 : 8, denoiseSamples: 4, gammaCorrection: false });
    c.addPass(ao); this.ao = ao;
    this.bloom = new UnrealBloomPass(new THREE.Vector2(w, h), 0.35, 0.55, 0.92); c.addPass(this.bloom);
    c.addPass(new OutputPass());
    if (this.quality === 'hd') c.addPass(new SMAAPass(w * this.dpr, h * this.dpr));
    this.composer = c;
  }
  resize() { this.renderer.setSize(innerWidth, innerHeight); this.composer?.setSize(innerWidth, innerHeight); }
  // gather emissive materials (lamps, signs, windows, headlights) and wet-able ground materials once the world is in
  collect(root) {
    const seen = new Set();
    root.traverse((o) => {
      const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of ms) {
        if (!m || seen.has(m)) continue; seen.add(m);
        if (m.emissive && m.emissive.getHex() !== 0) this.emissive.push([m, m.emissiveIntensity ?? 1]);
        if (WET.test(m.name || '') && m.roughness !== undefined) this.wet.push([m, m.roughness, m.color.clone()]);
      }
    });
  }
  makeClouds() {          // a soft cloud deck that drifts with the wind; thick and grey in rain, faint at night
    const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); let sd = 7; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 140; i++) { const x = R() * 512, y = R() * 512, r = 18 + R() * 70, a = 0.05 + R() * 0.12;
      for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) { const gr = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x + ox - r, y + oy - r, 2 * r, 2 * r); } }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: 0.9, depthWrite: false, fog: false, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(new THREE.CircleGeometry(3200, 48), m); mesh.rotation.x = Math.PI / 2; mesh.position.y = 420; mesh.renderOrder = -1; mesh.frustumCulled = false; this.scene.add(mesh); return mesh;
  }
  makeStars() {
    const n = 1800, p = new Float32Array(n * 3); const R = 1800;
    for (let i = 0; i < n; i++) { const u = Math.random(), v = Math.random() * 0.9 + 0.1; const th = u * Math.PI * 2, ph = Math.acos(v);
      p[i * 3] = R * Math.sin(ph) * Math.cos(th); p[i * 3 + 1] = R * Math.cos(ph); p[i * 3 + 2] = R * Math.sin(ph) * Math.sin(th); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const m = new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false, fog: false });
    const s = new THREE.Points(g, m); s.frustumCulled = false; s.renderOrder = -1; this.scene.add(s); return s;
  }
  makeRain() {
    const n = 5000, p = new Float32Array(n * 6); for (let i = 0; i < n; i++) { const x = (Math.random() - 0.5) * 60, y = Math.random() * 30, z = (Math.random() - 0.5) * 60;
      p.set([x, y, z, x + 0.06, y - 1.1, z], i * 6); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const m = new THREE.LineBasicMaterial({ color: 0xd6e4f2, transparent: true, opacity: 0, depthWrite: false });
    const l = new THREE.LineSegments(g, m); l.frustumCulled = false; this.scene.add(l); return l;
  }
  update(dt, player, under) {
    this.time = (this.time + dt * this.speed) % 24; this.rain += (this.rainTarget - this.rain) * Math.min(1, dt * 0.5);
    const t = this.time, r = this.rain;
    const el = Math.sin(Math.PI * (t - 6) / 12) * 62, az = 100 + (t - 6) / 12 * 160;   // degrees
    const day = THREE.MathUtils.smoothstep(el, -6, 8); this.night = 1 - day; GLOBAL.uNight.value = this.night;
    const sd = this.sunDir.setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - Math.max(el, -10)), THREE.MathUtils.degToRad(az));
    this.sky.material.uniforms.sunPosition.value.copy(sd); this.sky.material.uniforms.turbidity.value = 8 + 10 * r;
    this.sky.material.uniforms.rayleigh.value = 1.4 + 1.5 * (1 - Math.min(1, Math.max(0, el / 20)));
    // light: sun by day (warm when low), a cool moon by night, both dimmed by rain clouds
    const low = 1 - THREE.MathUtils.smoothstep(el, 4, 40);   // a long warm golden-hour window, like Indian evening light
    const lightDir = day > 0.25 ? sd : new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(40), THREE.MathUtils.degToRad(az + 180));
    this.sun.color.copy(C(0xffe2bd).lerp(C(0xff9448), low * 0.9)).lerp(C(0x9db4ff), this.night);
    this.sun.intensity = (day > 0.25 ? 4.4 * day : 0.35) * (1 - 0.75 * r) * (under ? 0.0 : 1);
    this.hemi.intensity = (0.18 + 0.34 * day) * (1 - 0.3 * r) * (under ? 0.7 : 1);
    this.hemi.color.copy(C(0xa9c8ff).lerp(C(0x2a3a66), this.night)); this.hemi.groundColor.copy(C(0x6a4a2c).lerp(C(0x101018), this.night));   // cool sky fill, warm bounce
    this.scene.environmentIntensity = (0.2 + 0.32 * day) * (1 - 0.3 * r) * (under ? 0.6 : 1);
    if (this.indoor) { this.sun.intensity *= 0.15; this.hemi.intensity *= 0.5; this.scene.environmentIntensity *= 0.55; }   // indoors: lamp-lit, warm, not sunlit
    const key = Math.round(el / 3) * 3 + Math.round(r * 4) * 1000;
    if (this.pmrem && key !== this.envKey) {        // re-bake the sky into the environment map when the sun moved ~3 degrees
      this.envKey = key; const su = this.envSky.material.uniforms, mu = this.sky.material.uniforms;
      for (const k of ['turbidity', 'rayleigh', 'mieCoefficient', 'mieDirectionalG']) su[k].value = mu[k].value; su.sunPosition.value.copy(mu.sunPosition.value);
      const rt = this.pmrem.fromScene(this.envScene, 0, 1, 5000); this.envRT?.dispose(); this.envRT = rt; this.scene.environment = rt.texture;
    }
    const p = player.root.position; const tx = (this.sun.shadow.camera.right * 2) / this.sun.shadow.mapSize.x;
    const sp = new THREE.Vector3(Math.round(p.x / tx) * tx, Math.round(p.y / tx) * tx, Math.round(p.z / tx) * tx);
    this.sun.position.copy(sp).addScaledVector(lightDir, 120); this.sun.target.position.copy(sp);
    if (this.clouds) {      // drift + tint
      const cm = this.clouds.material; cm.map.offset.x += dt * 0.0016; cm.map.offset.y += dt * 0.0007; this.clouds.position.x = player.root.position.x; this.clouds.position.z = player.root.position.z;
      cm.opacity = (0.25 + 0.65 * day + 0.35 * r) * (under ? 0 : 1); cm.color.setRGB(1, 1, 1).lerp(new THREE.Color(0xf2b48a), low * day * 0.8).lerp(new THREE.Color(0x6d737b), r * 0.8).multiplyScalar(0.25 + 0.75 * day);
    }
    // fog + exposure
    const f = this.scene.fog; const dayFog = C(0xc9d2dc).lerp(C(0xf0b27a), Math.min(1, low * day * 1.15)).lerp(C(0x8d96a0), r);
    f.color.copy(under ? C(0x101216) : dayFog.lerp(C(0x0b1020), this.night)); f.near = under ? 40 : 70 - 40 * r; f.far = under ? 300 : 560 - 260 * r;
    this.renderer.toneMappingExposure = (this.expBase ?? 0.66) + 0.40 * this.night; if (this.flatEm) this.flatEm.value = 0.5 + 0.9 * this.night;
    this.stars.material.opacity = this.night * (1 - r) * (under ? 0 : 0.9); this.stars.position.copy(this.camera.position);
    // emissives: lamps/signs/headlights keep a little glow by day; lit windows come on only after dark (no midday glare)
    for (const [m, base] of this.emissive) m.emissiveIntensity = base * (m.userData.nightOnly ? (0.05 + 1.5 * this.night) : m.userData.nightGlow ? (0.15 + 1.1 * this.night) : (0.8 + 0.7 * this.night));
    // bloom only for light sources: while the sky is still bright (day, dusk) keep the threshold above the sky's HDR level
    const skyBright = THREE.MathUtils.smoothstep(el, -14, 2) * (under ? 0 : 1);
    if (this.bloom) { this.bloom.strength = 0.2 + 0.35 * this.night * (1 - skyBright); this.bloom.threshold = 1.1 + 6.0 * skyBright; this.bloom.radius = 0.4; }
    // street lamp pool: the 6 lamps nearest Avir get real lights at night
    this.tLamp = (this.tLamp || 0) - dt;
    if (this.tLamp <= 0 && this.lamps.length) {
      this.tLamp = 0.5; const near = this.lamps.map((q) => [q, q.distanceToSquared(p)]).sort((a, b) => a[1] - b[1]).slice(0, this.lampLights.length);
      near.forEach(([q], i) => this.lampLights[i].position.copy(q).add(new THREE.Vector3(0, -0.4, 0)));
    }
    for (const l of this.lampLights) { l.intensity = under ? 0 : 14 * this.night; l.distance = 16; }
    if (under && this.metroLamps?.length && !this.indoor) {
      if ((this.tMetro = (this.tMetro || 0) - dt) <= 0) { this.tMetro = 0.5; this.metroNear = this.metroLamps.map((q) => [q, q.distanceToSquared(p)]).sort((a, b) => a[1] - b[1]).slice(0, 6).map((x) => x[0]); }
      (this.metroNear || []).forEach((q, i) => { const l = this.lampLights[i]; l.position.copy(q); l.intensity = 9; l.distance = 14; });
    }
    const roomL = this.indoor || this.trainLights;
    if (roomL) {      // inside a building or a coach: the light pool becomes its ceiling lights; no rain indoors
      this.lampLights.forEach((l, i) => { const L = roomL[i]; if (L) { l.position.copy(L[0]); l.color.setHex(L[1]); l.intensity = L[2] * 1.15; l.distance = 10; } else l.intensity = 0; });
    } else for (const l of this.lampLights) l.color.setHex(0xffc98a);
    if (this.headlight) { const l = this.lampLights[5]; l.position.copy(this.headlight); l.intensity = 70; l.distance = 45; }   // the metro cab's headlamp lights the tunnel ahead
    // rain + wet ground
    const dm = this.drops.material; dm.opacity = 0.7 * r * (under || this.indoor ? 0 : 1);
    if (r > 0.01 && !under) {
      const a = this.drops.geometry.attributes.position, arr = a.array, c = this.camera.position, fall = dt * 22;
      for (let i = 0; i < arr.length; i += 6) {
        arr[i + 1] -= fall; arr[i + 4] -= fall;
        if (arr[i + 1] < c.y - 6) { const x = c.x + (Math.random() - 0.5) * 60, z = c.z + (Math.random() - 0.5) * 60, y = c.y + 14 + Math.random() * 10;
          arr[i] = x; arr[i + 1] = y; arr[i + 2] = z; arr[i + 3] = x + 0.06; arr[i + 4] = y - 1.1; arr[i + 5] = z; }
      }
      a.needsUpdate = true;
    }
    for (const [m, rough, col] of this.wet) { m.roughness = THREE.MathUtils.lerp(rough, 0.12, r); m.color.copy(col).multiplyScalar(1 - 0.35 * r); }
  }
  render(dt) {
    this.frameN++; this.renderer.shadowMap.needsUpdate = this.frameN % this.shadowEvery === 0 || this.forceShadow; this.forceShadow = false;   // shadows every 1-3 frames
    if (this.composer) this.composer.render(dt); else this.renderer.render(this.scene, this.camera);
    // adaptive resolution: hold ~45+ fps on phones / slow laptops
    if (dt > 0) { this.fpsAvg = this.fpsAvg * 0.95 + (1 / dt) * 0.05; this.tAdapt += dt; }
    if (this.tAdapt > 2.5) {
      this.tAdapt = 0; let d = this.dpr;
      if (this.fpsAvg < 34 && d > this.minDpr) d = Math.max(this.minDpr, d - 0.15); else if (this.fpsAvg > 55 && d < this.maxDpr) d = Math.min(this.maxDpr, d + 0.1);
      if (d !== this.dpr) { this.dpr = d; this.renderer.setPixelRatio(d); this.composer?.setPixelRatio(d); this.resize(); }
    }
  }
  clock() { const h = Math.floor(this.time), m = Math.floor((this.time - h) * 60); return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`; }
}

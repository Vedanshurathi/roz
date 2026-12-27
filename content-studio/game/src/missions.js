// Missions + RozCoins: a short list of goals across the world, a beacon and a direction/distance hint for the active one,
// a timer for the timed run, and 12 spinning coins to collect. Progress stays in this browser (localStorage).
import * as THREE from 'three';

const COINS = [[18.6, 1.0, -5], [120, 1.0, 5.6], [0, 1.0, -40], [0, 2.4, 150], [65, 8.6, 150], [-30, 2.4, 161], [250, -9.0, 12.5],
               [640, -9.0, 12.5], [474, 1.0, 5.6], [520, 1.0, -24], [640, 1.0, 60], [720, 2.4, 139]];
export const MISSIONS = [
  { id: 'office', title: 'Office pahuncho! 🏢', desc: 'Reach the RozBazaar HQ lobby in Cyber City within 4 minutes. Tip: Metro A1 from Avir Chowk.', target: 'AREA_co_roz', r: 7, time: 240 },
  { id: 'local', title: 'Local pakdo! 🚆', desc: 'Ride the Avir Local from Avir Nagar and get off at Cyber City.', target: 'AREA_Cyber_City_Halt', r: 999, needRide: 'LP' },
  { id: 'chai', title: 'Chai break ☕', desc: 'Walk to the Chai Tapri on the Cyber City market street.', target: 'AREA_shop_4', r: 4.5 },
  { id: 'studio', title: 'Studio time 🎬', desc: 'Visit Unfiltered Studios — Avir’s creator studio.', target: 'AREA_co_unf', r: 7 },
  { id: 'metro', title: 'Metro ride 🚇', desc: 'Take Metro A1 between Avir Chowk and Cyber City.', target: 'AREA_Cyber_City_Metro', r: 999, needRide: 'MT' },
  { id: 'coins', title: 'RozCoin hunt 🪙', desc: 'Collect all 12 RozCoins hidden around Avir’s world.', coins: true },
];
const load = () => { try { return JSON.parse(localStorage.getItem('avirWorld') || '{}'); } catch { return {}; } };
const save = (d) => { try { localStorage.setItem('avirWorld', JSON.stringify(d)); } catch { /* private mode */ } };

export class Missions {
  constructor(scene, markers, sound) {
    this.scene = scene; this.M = markers; this.sound = sound; this.data = Object.assign({ done: {}, coins: [], best: {} }, load());
    this.active = MISSIONS.find((m) => !this.data.done[m.id]) || MISSIONS[0]; this.t0 = null; this.rode = {};
    const gold = new THREE.MeshStandardMaterial({ color: 0xffc23d, metalness: 1, roughness: 0.25, emissive: 0xff9a00, emissiveIntensity: 0.6 });
    const geo = new THREE.CylinderGeometry(0.42, 0.42, 0.1, 28); geo.rotateX(Math.PI / 2);
    this.coins = COINS.map((p, i) => { const m = new THREE.Mesh(geo, gold); m.position.set(...p); m.visible = !this.data.coins.includes(i); m.castShadow = true; scene.add(m); return m; });
    this.beacon = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 60, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xffb347, transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide }));
    scene.add(this.beacon);
    this.el = { box: document.getElementById('mission'), list: document.getElementById('mlist'), toast: document.getElementById('toast') };
    this.el.box.addEventListener('click', (e) => { e.stopPropagation(); this.el.list.style.display = this.el.list.style.display === 'block' ? 'none' : 'block'; this.renderList(); });
    document.getElementById('mbtn2').addEventListener('click', (e) => { e.stopPropagation(); this.el.list.style.display = this.el.list.style.display === 'block' ? 'none' : 'block'; this.renderList(); });
    this.el.list.addEventListener('click', (e) => { const id = e.target.closest('[data-m]')?.dataset.m; if (!id) return; this.select(id); this.el.list.style.display = 'none'; e.stopPropagation(); });
  }
  select(id) { this.active = MISSIONS.find((m) => m.id === id); this.t0 = this.active.time ? performance.now() / 1000 : null; this.rode = {}; this.toast(`🎯 ${this.active.title}`); }
  renderList() {
    this.el.list.innerHTML = '<b>Missions</b>' + MISSIONS.map((m) => `<div data-m="${m.id}" class="${m === this.active ? 'act' : ''}">${this.data.done[m.id] ? '✅' : '⬜'} ${m.title}<small>${m.desc}${this.data.best[m.id] ? ` · best ${this.data.best[m.id]}s` : ''}</small></div>`).join('')
      + `<small style="opacity:.7">RozCoins: ${this.data.coins.length} / ${COINS.length}</small>`;
  }
  toast(msg) { const t = this.el.toast; t.textContent = msg; t.style.opacity = 1; clearTimeout(this.tt); this.tt = setTimeout(() => (t.style.opacity = 0), 2600); }
  complete(m) {
    this.data.done[m.id] = true; let extra = '';
    if (m.time && this.t0 !== null) { const s = Math.round(performance.now() / 1000 - this.t0); if (!this.data.best[m.id] || s < this.data.best[m.id]) this.data.best[m.id] = s; extra = ` in ${s}s`; }
    save(this.data); this.onCoin?.(5); this.sound.fanfare(); this.toast(`🏆 ${m.title.replace(/ \S+$/, '')} — done${extra}!`);
    const next = MISSIONS.find((x) => !this.data.done[x.id]); if (next) setTimeout(() => this.select(next.id), 2800); else this.active = null;
  }
  update(dt, player, trains) {
    const p = player.root.position; const now = performance.now() / 1000;
    for (let i = 0; i < this.coins.length; i++) {
      const c = this.coins[i]; if (!c.visible) continue; c.rotation.y += dt * 2.5; c.position.y += Math.sin(now * 2 + i) * 0.003;
      if (c.position.distanceTo(p.clone().add(new THREE.Vector3(0, 1, 0))) < 1.6) { c.visible = false; this.data.coins.push(i); save(this.data); this.sound.coin(); this.toast(`🪙 RozCoin ${this.data.coins.length} / ${COINS.length} · +₹20`); this.onCoin?.(1); }
    }
    const m = this.active; let line = '';
    if (m) {
      if (player.riding) this.rode[player.riding.st.k] = true;
      let target = m.target ? this.M[m.target] : null;
      if (m.coins) { const left = this.coins.filter((c) => c.visible); target = left.sort((a, b) => a.position.distanceTo(p) - b.position.distanceTo(p))[0]?.position;
        if (!left.length) this.complete(m); }
      this.target = target;
      if (this.active === m && target) {
        const dx = target.x - p.x, dz = target.z - p.z, d = Math.hypot(dx, dz);
        const ok = m.needRide ? (this.rode[m.needRide] && !player.riding && d < 140) : d < m.r;
        if (ok && !m.coins) this.complete(m);
        const ang = Math.atan2(dx, dz) - (player.yaw + Math.PI); const arrow = ['⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️', '↖️'][((Math.round(-ang / (Math.PI / 4)) % 8) + 8) % 8];
        line = `${arrow} ${d < 1000 ? Math.round(d) + ' m' : (d / 1000).toFixed(1) + ' km'}`;
        this.beacon.visible = true; this.beacon.position.set(target.x, target.y + 30, target.z);
      } else this.beacon.visible = false;
      let timer = ''; if (m.time && this.t0 !== null) { const left = Math.max(0, m.time - (now - this.t0)); timer = ` · ⏱ ${Math.floor(left / 60)}:${String(Math.floor(left % 60)).padStart(2, '0')}`;
        if (left <= 0) { this.toast('⏰ Time up! Try again from the missions list'); this.t0 = null; } }
      this.el.box.innerHTML = `<b>${m.title}</b>${timer} <em>${line}</em><br><span>${m.desc}</span>`;
    } else { this.beacon.visible = false; this.el.box.innerHTML = '<b>All missions done 🏆</b><br><span>Free roam!</span>'; }
    this.el.box.style.display = 'block';
  }
}

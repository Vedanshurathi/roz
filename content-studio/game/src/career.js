// v10 creator career + progression: record real gameplay clips (canvas + game audio, with an "AI creator" label burned
// in), upload them to AvirTube where views and subscribers grow over time, XP and levels, daily login streak rewards,
// three daily tasks and trophies. Everything is saved in this browser.

const TITLES = {   // event -> vlog title (the strongest event in a recording names the video)
  metro_drive: 'Maine METRO chalayi! 🚇 Perfect stop?', perfect_stop: 'THEEK NISHAN! Metro perfect stop 🎯', delivery: 'RozBazaar se sabzi aayi 🥬🛺', office: 'Office tour: {co} 🏢',
  studio: 'Mera creator studio 🎥 (behind the scenes)', house: 'Padosi ke ghar chai pe 🏠☕', cow: 'Gaay ne traffic rok diya 🐄😂', bike: 'Bike ride through Avir Nagar 🏍️', auto: 'Auto wale bhaiya ke saath 🛺',
  train: 'Avir Local mein safar 🚆', talk: 'Logon se baat ki — Avir Nagar 🗣️', food: 'Street food try kiya 🍛', cook: 'Ghar pe sabzi banayi 🍲', rain: 'Baarish mein Avir World 🌧️', night: 'Raat ka Avir World ✨', car: 'Avir ki car drive 🚗',
};
const WEIGHT = { perfect_stop: 9, metro_drive: 8, studio: 7, delivery: 7, office: 6, house: 6, cow: 5, bike: 5, train: 5, auto: 4, cook: 4, car: 4, food: 3, talk: 3, rain: 3, night: 3 };
const TASKS = [['talk', 3, 'Talk to 3 people'], ['house', 2, 'Visit 2 homes'], ['food', 1, 'Eat street food'], ['train', 1, 'Ride a train or metro'], ['video', 1, 'Upload a vlog to AvirTube'],
  ['metro_drive', 1, 'Drive Metro A1'], ['office', 1, 'Visit a company office'], ['work', 3, 'Do 3 work shifts'], ['bike', 1, 'Ride Avir’s bike'], ['delivery', 1, 'Get a RozBazaar delivery'], ['cook', 1, 'Cook at home']];
export const TROPHIES = [['first_talk', '🗣️', 'Namaste!', 'Talk to someone', (S) => S.talk >= 1], ['talk25', '🤝', 'Social star', 'Talk to 25 people', (S) => S.talk >= 25],
  ['house1', '🏠', 'Padosi', 'Visit a neighbour’s home', (S) => S.house >= 1], ['house10', '🏘️', 'Mohalla favourite', 'Visit 10 homes', (S) => S.house >= 10],
  ['office6', '🏢', 'Corporate tour', 'Visit every company office', (S) => (S.offices || []).length >= 6], ['work10', '💼', 'Hard worker', 'Do 10 work shifts', (S) => S.work >= 10],
  ['perfect', '🎯', 'Theek nishan', 'A perfect metro stop', (S) => S.perfect_stop >= 1], ['delivery3', '🛺', 'Regular customer', '3 RozBazaar deliveries', (S) => S.delivery >= 3],
  ['video1', '🎥', 'First upload', 'Upload a vlog', (S) => S.video >= 1], ['subs1k', '🥉', '1K family', '1,000 subscribers', (S, s) => s.subs >= 1000],
  ['subs100k', '🥈', 'Silver play button', '100,000 subscribers', (S, s) => s.subs >= 100000], ['streak7', '🔥', 'Week streak', 'Play 7 days in a row', (S, s) => (s.daily?.streak || 0) >= 7],
  ['level10', '⭐', 'Level 10', 'Reach level 10', (S, s) => s.level >= 10], ['cook3', '🍲', 'Ghar ka khana', 'Cook 3 meals', (S) => S.cook >= 3], ['cow', '🐄', 'Gau mata', 'Meet a cow', (S) => S.cow >= 1]];
const today = () => new Date().toDateString();

export class Career {
  constructor(life, ui) {
    this.L = life; this.ui = ui; const s = life.s;
    Object.assign(s, { xp: s.xp || 0, level: s.level || 1, subs: s.subs || 0, videos: s.videos || [], stats: s.stats || {}, ach: s.ach || {} });
    this.rec = null; this.t = 0;
  }
  get s() { const s = this.L.s; s.videos ||= []; s.stats ||= {}; s.ach ||= {}; s.xp ??= 0; s.level ??= 1; s.subs ??= 0; return s; }   // old saves get the new fields
  need(l) { return 120 * l; }
  xp(n, why) {
    const s = this.s; s.xp += n; let up = false; while (s.xp >= this.need(s.level)) { s.xp -= this.need(s.level); s.level++; up = true; }
    if (up) { const pay = 150 * s.level; this.L.money(pay); this.ui.toast(`⭐ LEVEL ${s.level}! +₹${pay} — keep going!`); this.ui.sound?.fanfare(); this.trophies(); }
    this.L.save(); this.ui.refresh?.();
  }
  event(k, extra) {
    const S = this.s.stats; S[k] = (S[k] || 0) + 1; if (k === 'office' && extra) { S.offices = [...new Set([...(S.offices || []), extra])]; }
    if (this.rec) { this.rec.ev[k] = (this.rec.ev[k] || 0) + 1; if (extra) this.rec.co = extra; }
    const d = this.s.daily; if (d && d.tasks) for (const t of d.tasks) if (t.k === k && t.n < t.goal) { t.n++; if (t.n === t.goal) { this.L.money(120); this.xp(60); this.ui.toast(`✅ Daily task: ${t.label} · +₹120`); } }
    this.xp({ talk: 8, house: 25, office: 25, work: 15, food: 8, cook: 20, train: 15, metro_drive: 30, perfect_stop: 40, delivery: 30, bike: 10, car: 10, cow: 10, video: 40, auto: 15 }[k] || 5, k);
    this.trophies();
  }
  trophies() {
    const s = this.s; for (const [id, e, name, , test] of TROPHIES) if (!s.ach[id] && test(s.stats, s)) { s.ach[id] = Date.now(); this.ui.toast(`🏆 Trophy: ${e} ${name}`); this.L.money(200); }
    this.L.save();
  }
  // daily login streak + 3 tasks for today
  daily() {
    const s = this.s; const d = s.daily || {}; const t = today(); if (d.day === t) return null;
    const yest = new Date(Date.now() - 864e5).toDateString(); const streak = d.day === yest ? (d.streak || 0) + 1 : 1; const reward = [100, 150, 200, 300, 400, 600, 1000][Math.min(6, streak - 1)];
    const pool = [...TASKS].sort(() => Math.random() - 0.5).slice(0, 3).map(([k, goal, label]) => ({ k, goal, label, n: 0 }));
    s.daily = { day: t, streak, tasks: pool, claimed: false, reward }; this.L.save(); return s.daily;
  }
  claimDaily() { const d = this.s.daily; if (!d || d.claimed) return; d.claimed = true; this.L.money(d.reward); this.xp(30); this.trophies(); }
  // ---------- recording real clips
  canRecord() { return typeof MediaRecorder !== 'undefined' && !!HTMLCanvasElement.prototype.captureStream; }
  startRec(srcCanvas, audioCtx, master) {
    if (this.rec) return; const w = Math.min(1280, srcCanvas.width), h = Math.round(w * srcCanvas.height / srcCanvas.width);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    const stream = c.captureStream(30); let dest = null;
    if (audioCtx && master) { try { dest = audioCtx.createMediaStreamDestination(); master.connect(dest); dest.stream.getAudioTracks().forEach((tr) => stream.addTrack(tr)); } catch { dest = null; } }
    const type = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'].find((m) => MediaRecorder.isTypeSupported?.(m)) || '';
    let mr = null; try { mr = new MediaRecorder(stream, type ? { mimeType: type, videoBitsPerSecond: 6e6 } : undefined); } catch { mr = null; }
    const chunks = []; if (mr) { mr.ondataavailable = (e) => e.data.size && chunks.push(e.data); mr.start(500); }
    this.rec = { c, g, mr, chunks, type, t0: performance.now(), ev: {}, dest, master };
  }
  frame(src, filter) {      // copy the game frame + the AI-creator label into the recording canvas
    const r = this.rec; if (!r) return; const { g, c } = r; g.filter = filter || 'none'; g.drawImage(src, 0, 0, c.width, c.height); g.filter = 'none';
    const fs = Math.round(c.height / 30); g.font = `800 ${fs}px system-ui`; g.textAlign = 'right'; g.fillStyle = 'rgba(0,0,0,.4)'; g.fillRect(c.width - fs * 12.5, c.height - fs * 1.9, fs * 12.5, fs * 1.9);
    g.fillStyle = '#ffb347'; g.fillText('AVIR WORLD', c.width - fs * 0.5, c.height - fs * 0.9); g.font = `600 ${Math.round(fs * 0.5)}px system-ui`; g.fillStyle = '#fff'; g.fillText('Avir is an AI 3D creator · game footage', c.width - fs * 0.5, c.height - fs * 0.3);
  }
  stopRec() {
    const r = this.rec; if (!r) return null; this.rec = null; const secs = (performance.now() - r.t0) / 1000;
    try { r.dest && r.master.disconnect(r.dest); } catch { /* ignore */ }
    const ev = r.ev; const top = Object.keys(ev).sort((a, b) => (WEIGHT[b] || 1) - (WEIGHT[a] || 1))[0];
    const variety = Object.keys(ev).length; const quality = Math.min(10, 1 + variety * 1.4 + Math.min(3, secs / 20) + (WEIGHT[top] || 0) * 0.4);
    const n = this.s.videos.length + 1; const title = top ? TITLES[top].replace('{co}', r.co || 'RozBazaar HQ') : `Avir World vlog #${n}`;
    const v = { id: n, title, quality: +quality.toFixed(1), t0: Date.now(), views: 0, likes: 0, secs: Math.round(secs) }; this.s.videos.unshift(v); this.event('video'); this.L.save();
    const done = new Promise((res) => { if (!r.mr) return res(null); r.mr.onstop = () => res(new Blob(r.chunks, { type: r.type || 'video/webm' })); try { r.mr.stop(); } catch { res(null); } });
    return { video: v, blob: done, ext: (r.type || '').includes('mp4') ? 'mp4' : 'webm' };
  }
  // views grow over real time: fast at first, then slower; better vlogs and a bigger channel get more
  update(dt) {
    this.t += dt; if (this.t < 2) return; this.t = 0; const s = this.s; let gained = 0, money = 0;
    for (const v of s.videos.slice(0, 30)) {
      const age = (Date.now() - v.t0) / 1000; const target = Math.round((200 + s.subs * 0.35) * Math.pow(v.quality, 1.6) * (1 - Math.exp(-age / 240)));
      if (target > v.views) { const d = target - v.views; v.views = target; v.likes = Math.round(v.views * 0.06); gained += d; }
    }
    if (gained) { const subs = Math.round(gained / 28); s.subs += subs; money = Math.round(gained / 1000 * 25); if (money) this.L.money(money); this.trophies(); this.L.save(); this.ui.refresh?.(); }
  }
}
export const fmt = (n) => n >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : n >= 1e3 ? `${(n / 1e3).toFixed(1)}K` : `${n}`;

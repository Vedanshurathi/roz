// Sound, all synthesized with WebAudio (no audio files): city hum, underground rumble, rain, car horns, train horns,
// coin pings and a mission fanfare. Starts on the Play click (browsers need a gesture).
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; }
  start() {
    try { this.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    const c = this.ctx; this.master = c.createGain(); this.master.gain.value = 0.8; this.master.connect(c.destination);
    const noise = (kind) => { const b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); let last = 0;
      for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; if (kind === 'brown') { last = (last + 0.02 * w) / 1.02; d[i] = last * 3.5; } else d[i] = w; }
      const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.start(); return s; };
    const chain = (src, type, freq, q = 0.7) => { const f = c.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; const g = c.createGain(); g.gain.value = 0; src.connect(f); f.connect(g); g.connect(this.master); return g; };
    this.hum = chain(noise('brown'), 'lowpass', 380); this.rumble = chain(noise('brown'), 'lowpass', 120); this.rainG = chain(noise('white'), 'bandpass', 1600, 0.4);
  }
  update(dt, { under, rain, honk, moving }) {
    if (!this.ctx || !this.on) return; const t = this.ctx.currentTime;
    this.hum.gain.setTargetAtTime(under ? 0 : 0.05, t, 0.6); this.rumble.gain.setTargetAtTime(under ? 0.09 + (moving ? 0.08 : 0) : 0, t, 0.5);
    this.rainG.gain.setTargetAtTime(under ? 0.02 * rain : 0.22 * rain, t, 0.8);
    if (honk) this.horn();
  }
  tone(freqs, dur, type = 'square', vol = 0.06, delay = 0) {
    if (!this.ctx || !this.on) return; const c = this.ctx, t = c.currentTime + delay;
    for (const f of freqs) { const o = c.createOscillator(); o.type = type; o.frequency.value = f; const g = c.createGain();
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.02); g.gain.setValueAtTime(vol, t + dur - 0.05); g.gain.linearRampToValueAtTime(0, t + dur);
      o.connect(g); g.connect(this.master); o.start(t); o.stop(t + dur + 0.05); }
  }
  rate(key, sec) { const n = performance.now() / 1000; if ((this.last[key] || 0) + sec > n) return false; this.last[key] = n; return true; }
  horn() { if (this.rate('horn', 1.4)) { this.tone([415, 523], 0.18, 'square', 0.035); this.tone([415, 523], 0.22, 'square', 0.035, 0.26); } }
  trainHorn(dist) { if (this.rate('train', 6)) this.tone([233, 294, 349], 1.3, 'sawtooth', 0.05 * Math.max(0.2, 1 - dist / 250)); }
  coin() { this.tone([988], 0.09, 'sine', 0.12); this.tone([1319], 0.22, 'sine', 0.12, 0.08); }
  fanfare() { [523, 659, 784, 1047].forEach((f, i) => this.tone([f], 0.22, 'triangle', 0.1, i * 0.13)); }
  engine(v) {             // car engine: a low sawtooth whose pitch follows the speed
    if (!this.ctx || !this.on) return; const c = this.ctx;
    if (!this.eng) { const o = c.createOscillator(); o.type = 'sawtooth'; const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 500; const g = c.createGain(); g.gain.value = 0;
      o.connect(f); f.connect(g); g.connect(this.master); o.start(); this.eng = { o, g }; }
    const t = c.currentTime; this.eng.o.frequency.setTargetAtTime(38 + Math.abs(v) * 4.2, t, 0.1); this.eng.g.gain.setTargetAtTime(0.035 + Math.min(0.05, Math.abs(v) * 0.003), t, 0.1);
    clearTimeout(this.engT); this.engT = setTimeout(() => this.eng && this.eng.g.gain.setTargetAtTime(0, this.ctx.currentTime, 0.2), 200);
  }
  toggle() { this.on = !this.on; if (this.master) this.master.gain.value = this.on ? 0.8 : 0; return this.on; }
}

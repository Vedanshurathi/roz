// v12: real voices. Conversation lines, greetings, the delivery rider and the auto driver are pre-recorded (Kokoro, offline) in
// assets/voice; this plays the clip that matches the on-screen text. Women / men speak with different voices, Avir with his own.
const KEY = (t) => t.replace(/[^\p{L}\p{N}]+/gu, '').toLowerCase();
export class Voice {
  constructor(base) { this.base = base; this.idx = null; this.cur = null; this.on = true;
    this.ready = fetch(`${base}/index.json`).then((r) => r.json()).then((j) => { this.idx = j; }).catch(() => {}); }
  // who: 'f' | 'm' (a person), 'a' (Avir), or a fixed id such as 'greet_aunty'
  say(text, who, vol = 1) {
    if (!this.on || !this.idx) return 0; const e = who && this.idx[who] ? this.idx[who] : this.idx[KEY(text)]; if (!e) return 0;
    const file = e.x || e[who] || e.f || e.m || e.a; if (!file) return 0;
    try { this.cur?.pause(); const a = new Audio(`${this.base}/${file}`); a.volume = vol; a.play().catch(() => {}); this.cur = a; } catch { return 0; }
    return 1;
  }
}

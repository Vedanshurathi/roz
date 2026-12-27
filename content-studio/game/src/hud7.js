// v7 HUD: a minimap (roads, rail, metro, places, Avir, vehicles, mission target), speech bubbles over people, and the
// in-coach "next station" LED board.
import * as THREE from 'three';

// three.js world coords: x east, z south. Roads/rails as [x0, z0, x1, z1, width]
const ROADS = [[-130, 5.6, 820, 5.6, 7.2], [640, 5.6, 640, 134, 4.5], [-100, 5.6, -100, 140, 8], [163, 5.6, 470, 5.6, 7.2]];
const RAIL = [[-420, 144, 1150, 144], [-420, 156, 1150, 156]];
const METRO = [[95, 12.5, 800, 12.5]];
export class Minimap {
  constructor(canvas, places) {
    this.c = canvas; this.g = canvas.getContext('2d'); this.places = places; this.n = 0; this.scale = 0.55;   // px per metre
    canvas.addEventListener('click', (e) => { e.stopPropagation(); this.scale = this.scale > 0.4 ? 0.22 : 0.55; });
  }
  draw(p, yaw, things) {
    if (this.n++ % 2) return;
    const { c, g } = this; const W = c.width, H = c.height, s = this.scale * (W / 150);
    const X = (x) => W / 2 + (x - p.x) * s, Z = (z) => H / 2 + (z - p.z) * s;
    g.clearRect(0, 0, W, H); g.save(); g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 1, 0, Math.PI * 2); g.clip();
    g.fillStyle = 'rgba(28,44,30,.82)'; g.fillRect(0, 0, W, H);
    g.lineCap = 'round';
    for (const [x0, z0, x1, z1, w] of ROADS) { g.strokeStyle = '#8d939c'; g.lineWidth = Math.max(3, w * s); g.beginPath(); g.moveTo(X(x0), Z(z0)); g.lineTo(X(x1), Z(z1)); g.stroke(); }
    g.setLineDash([4, 3]); g.strokeStyle = '#c8b089'; g.lineWidth = 1.5; for (const [x0, z0, x1, z1] of RAIL) { g.beginPath(); g.moveTo(X(x0), Z(z0)); g.lineTo(X(x1), Z(z1)); g.stroke(); }
    g.strokeStyle = '#b06bff'; g.lineWidth = 2; for (const [x0, z0, x1, z1] of METRO) { g.beginPath(); g.moveTo(X(x0), Z(z0)); g.lineTo(X(x1), Z(z1)); g.stroke(); } g.setLineDash([]);
    g.font = `${Math.round(W / 12)}px system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [e, q] of this.places) if (q) g.fillText(e, X(q.x), Z(q.z));
    for (const t of things) {
      if (!t.p) continue; let x = X(t.p.x), z = Z(t.p.z); const d = Math.hypot(x - W / 2, z - H / 2), R = W / 2 - 9;
      if (d > R) { if (!t.edge) continue; x = W / 2 + (x - W / 2) * R / d; z = H / 2 + (z - H / 2) * R / d; }
      g.fillStyle = t.col; g.beginPath(); g.arc(x, z, t.r || 4, 0, Math.PI * 2); g.fill(); if (t.e) { g.fillText(t.e, x, z - 10); }
    }
    g.translate(W / 2, H / 2); g.rotate(-yaw + Math.PI); g.fillStyle = '#ffb347'; g.strokeStyle = '#111'; g.lineWidth = 1.5;   // Avir arrow: faces the camera direction
    g.beginPath(); g.moveTo(0, -9); g.lineTo(6, 7); g.lineTo(0, 3); g.lineTo(-6, 7); g.closePath(); g.fill(); g.stroke();
    g.restore(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 2; g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 1, 0, Math.PI * 2); g.stroke();
    g.fillStyle = '#fff'; g.font = `bold ${Math.round(W / 13)}px system-ui`; g.fillText('N', W / 2, 10);
  }
}

// ---------------- speech bubbles: HTML labels pinned above people in 3D
const CHATTER = {
  any: ['Arre Avir bhai! 👋', 'Kya scene hai?', 'Selfie le lo bhai! 🤳', 'Aaj garmi bahut hai 🥵', 'Chai pi lo! ☕', 'RozBazaar se order kiya?', 'Video kab aa raha hai?', 'Bhai traffic dekho 😩'],
  station: ['Train kab aayegi?', 'Bheed toh dekho! 😮', 'Ticket le liya?', 'Platform 2 pe hai!', 'Local late hai aaj', 'Chalo jaldi, train aa gayi!'],
  metro: ['Metro A1 aa rahi hai', 'Darwaze se hatke 🙏', 'Agla station Cyber City', 'AC mein maza aa gaya'],
  cyber: ['Meeting hai 10 baje 😬', 'Lunch break! 🍛', 'Interview hai aaj 🤞', 'Vada pav khaoge?'],
};
export class Bubbles {
  constructor(root, camera) { this.root = root; this.cam = camera; this.list = []; this.t = 0; this.v = new THREE.Vector3(); }
  say(obj, text, sec = 3.2, yOff = 2.05) {
    const el = document.createElement('div'); el.className = 'bub'; el.textContent = text; this.root.appendChild(el);
    const b = { el, obj, pos: obj.isVector3 ? obj.clone() : null, t: sec, yOff }; this.list.push(b);
    if (this.list.length > 5) this.kill(this.list[0]); return b;
  }
  kill(b) { b.el.remove(); this.list.splice(this.list.indexOf(b), 1); }
  update(dt, ctx) {
    this.t -= dt;
    if (this.t <= 0 && ctx.walkers) {     // a random nearby person says something every few seconds
      this.t = 2.2 + Math.random() * 2.5; const cam = this.cam.position; const place = ctx.place;
      const pool = [...(CHATTER[place] || []), ...CHATTER.any];
      const near = ctx.walkers.filter((w) => w.obj.visible && !w.talking && w.obj.position.distanceTo(cam) < 26);
      const crowd = ctx.crowd.filter((c) => Math.abs(c[0] - cam.x) < 22 && Math.abs(c[2] - cam.z) < 22);
      const pickCrowd = crowd.length && (Math.random() < 0.5 || !near.length);
      if (pickCrowd) { const c = crowd[(Math.random() * crowd.length) | 0]; this.say(new THREE.Vector3(c[0], c[1], c[2]), pool[(Math.random() * pool.length) | 0], 3, 1.95); }
      else if (near.length) { const w = near[(Math.random() * near.length) | 0]; this.say(w.obj, pool[(Math.random() * pool.length) | 0]); }
    }
    const W = innerWidth, H = innerHeight;
    for (const b of [...this.list]) {
      b.t -= dt; if (b.t <= 0) { this.kill(b); continue; }
      const p = this.v.copy(b.pos || b.obj.position); p.y += b.yOff; const d = p.distanceTo(this.cam.position); p.project(this.cam);
      const vis = p.z < 1 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1 && d < 40;
      b.el.style.display = vis ? 'block' : 'none';
      if (vis) { b.el.style.transform = `translate(${(p.x * 0.5 + 0.5) * W}px, ${(-p.y * 0.5 + 0.5) * H}px) translate(-50%, -100%) scale(${Math.max(0.6, Math.min(1.1, 12 / d))})`; b.el.style.opacity = Math.min(1, b.t * 2); }
    }
  }
}

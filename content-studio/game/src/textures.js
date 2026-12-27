// Procedural canvas textures + a world-space triplanar patch for MeshStandardMaterial, so the exported boxes (no UVs)
// get tiles, asphalt, grass, gravel, windows and corrugated sheet without image downloads.
import * as THREE from 'three';

function canvas(size, draw) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); draw(g, size);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 16; t.generateMipmaps = true; return t;
}
function rnd(seed) { return () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; }
function noiseFill(g, s, base, spread, n, r0, r1, seed = 3) {
  const R = rnd(seed); g.fillStyle = base; g.fillRect(0, 0, s, s);
  for (let i = 0; i < n; i++) {
    const v = (R() - 0.5) * spread; const r = r0 + R() * (r1 - r0);
    g.fillStyle = v > 0 ? `rgba(255,255,255,${v})` : `rgba(0,0,0,${-v})`;
    const x = R() * s, y = R() * s; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    for (const [dx, dy] of [[s, 0], [-s, 0], [0, s], [0, -s]]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, 7); g.fill(); }
  }
}
export const TEX = {};
export const GLOBAL = { uNight: { value: 0 }, uTime: { value: 0 } };   // shared by every facade shader: 0 day .. 1 night
export function makeTextures() {
  TEX.tiles = canvas(1024, (g, s) => { g.fillStyle = '#c9c9c4'; g.fillRect(0, 0, s, s); const R = rnd(9);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const v = 196 + R() * 18; g.fillStyle = `rgb(${v},${v},${v - 3})`; g.fillRect(x * 128 + 2, y * 128 + 2, 124, 124); }
    g.globalAlpha = 0.25; noiseFill(g, s, 'rgba(0,0,0,0)', 0.12, 900, 0.6, 2.2); });
  TEX.asphalt = canvas(1024, (g, s) => noiseFill(g, s, '#55575b', 0.24, 6000, 0.5, 2.0, 5));
  TEX.grass = canvas(1024, (g, s) => { noiseFill(g, s, '#6f9636', 0.24, 7000, 0.6, 3.0, 11); g.globalAlpha = 0.18; noiseFill(g, s, 'rgba(0,0,0,0)', 0.5, 120, 14, 40, 12); });
  TEX.gravel = canvas(1024, (g, s) => noiseFill(g, s, '#77716a', 0.45, 9000, 1.0, 3.2, 7));
  TEX.concrete = canvas(1024, (g, s) => noiseFill(g, s, '#9c9a95', 0.16, 5000, 0.6, 4.0, 13));
  TEX.paving = canvas(1024, (g, s) => { g.fillStyle = '#8c857b'; g.fillRect(0, 0, s, s); const R = rnd(4);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { const v = 120 + R() * 30; g.fillStyle = `rgb(${v + 12},${v + 6},${v - 4})`; g.fillRect(x * 128 + (y % 2) * 64 + 2, y * 64 + 2, 124, 60); } });
  TEX.windows = canvas(256, (g, s) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, s, s); g.fillStyle = '#2b3442'; g.fillRect(56, 60, 144, 120);
    g.fillStyle = 'rgba(160,200,255,.35)'; g.fillRect(56, 60, 144, 30); g.fillStyle = '#d8d4cc'; g.fillRect(48, 182, 160, 10); });
  TEX.corr = canvas(256, (g, s) => { for (let x = 0; x < s; x++) { const v = 150 + 50 * Math.sin(x / s * Math.PI * 16); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 1, s); } });
  TEX.wallTile = canvas(256, (g, s) => { g.fillStyle = '#f2f2f2'; g.fillRect(0, 0, s, s); g.fillStyle = '#d9d9d9';
    for (let i = 0; i <= 4; i++) { g.fillRect(i * 64 - 1, 0, 2, s); g.fillRect(0, i * 64 - 1, s, 2); } });
  return TEX;
}

// Triplanar world-space mapping: tex tints the material colour; scale = metres per texture repeat.
export function triplanar(mat, tex, scale = 2.0, mode = 'all') {
  mat.userData.tri = { tex, scale };
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.triMap = { value: tex }; sh.uniforms.triScale = { value: 1.0 / scale }; sh.uniforms.uNight = GLOBAL.uNight;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vTriPos; varying vec3 vTriN;')
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
        vec4 triW = modelMatrix * vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          triW = modelMatrix * instanceMatrix * vec4(transformed, 1.0);
        #endif
        vTriPos = triW.xyz; vTriN = normalize(mat3(modelMatrix) * objectNormal);`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D triMap; uniform float triScale; uniform float uNight; varying vec3 vTriPos; varying vec3 vTriN;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        vec3 bw = pow(abs(normalize(vTriN)), vec3(4.0)); bw /= (bw.x + bw.y + bw.z);
        vec3 tp = vTriPos * triScale;
        vec4 tx = texture2D(triMap, tp.zy) * bw.x + texture2D(triMap, tp.xz) * bw.y + texture2D(triMap, tp.xy) * bw.z;
        ${mode === 'facade' ? `tx = mix(tx, vec4(1.0), bw.y);
        {   // Indian street look: every block gets its own pastel paint, darker floor bands and rain/grime streaks
          vec2 blk = floor(vTriPos.xz / 13.0); float hsh = fract(sin(dot(blk, vec2(41.3, 289.1))) * 43758.5453);
          vec3 pal[8]; pal[0] = vec3(0.95, 0.72, 0.68); pal[1] = vec3(0.95, 0.80, 0.45); pal[2] = vec3(0.66, 0.85, 0.72); pal[3] = vec3(0.62, 0.79, 0.92);
          pal[4] = vec3(0.86, 0.56, 0.40); pal[5] = vec3(0.94, 0.88, 0.75); pal[6] = vec3(0.79, 0.71, 0.90); pal[7] = vec3(0.98, 0.93, 0.86);
          int pi = int(hsh * 7.99); vec3 paint = pal[0]; for (int k = 1; k < 8; k++) if (k == pi) paint = pal[k];
          float wall = smoothstep(0.55, 0.75, dot(tx.rgb, vec3(0.333)));                   // only the plaster, not the window glass
          float band = 1.0 - 0.18 * (1.0 - smoothstep(0.0, 0.12, abs(fract(vTriPos.y / 3.0) - 0.04)));
          float streak = 1.0 - 0.16 * smoothstep(0.55, 1.0, fract(sin(floor(vTriPos.x * 1.7 + vTriPos.z * 1.7) * 12.9898) * 43758.5453)) * (1.0 - smoothstep(0.0, 9.0, mod(vTriPos.y, 9.0)));
          float dirt = 1.0 - 0.22 * (1.0 - smoothstep(0.0, 1.6, vTriPos.y));
          tx.rgb = mix(tx.rgb, tx.rgb * paint * 1.08, wall * (1.0 - bw.y)) * mix(1.0, band * streak * dirt, 1.0 - bw.y);
        }` : ''}
        diffuseColor.rgb *= tx.rgb * 1.25;
        float triH = dot(tx.rgb, vec3(0.333));`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = clamp(roughnessFactor * mix(1.18, 0.82, triH), 0.04, 1.0);
        ${mode === 'facade' ? 'float winGlass = (1.0 - smoothstep(0.25, 0.45, triH)) * (1.0 - bw.y); roughnessFactor = mix(roughnessFactor, 0.06, winGlass);' : ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        ${mode === 'facade' ? 'metalnessFactor = mix(metalnessFactor, 0.55, winGlass);' : ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        {   // bump from the texture's own detail (screen-space derivatives): grout, cracks and grain catch the light
          vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); float bx = dFdx(triH), by = dFdy(triH);
          vec3 r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1);
          vec3 grad = sign(det) * (bx * r1 + by * r2) * ${mode === 'facade' ? '0.35' : '0.9'}; normal = normalize(abs(det) * normal - grad);
        }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        ${mode === 'facade' ? `{   // lit windows after dark: dark texels of the window grid glow, about 60% of the rooms switched on
          float win = 1.0 - smoothstep(0.25, 0.45, dot(tx.rgb, vec3(0.333)));
          vec2 cell = floor((abs(bw.x) > abs(bw.z) ? tp.zy : tp.xy));
          float on = step(0.4, fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453));
          totalEmissiveRadiance += vec3(1.0, 0.78, 0.45) * win * on * uNight * (1.0 - bw.y) * 1.6;
        }` : ''}`);
  };
  mat.customProgramCacheKey = () => `tri-${tex.uuid}-${mode}`;
  mat.needsUpdate = true;
  return mat;
}

// Long video 1 ("Black hole mein gire toh?"), 16:9: Avir presents from the library armchair (lines 0-9) and the
// poolside cabana (lines 10-18). Landscape plates come from host3d/day_plates.py --land; the edit (bh_edit.py) cuts
// between this layer and the 3D scene clips from host3d/bh3d.py.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {AvirLayer, AvirLights} from '../ep1/Avir';
import {makePerf} from '../ep1/perfcore';
import {useT} from '../ep1/ui';
import DATA from './data.json';
import MORPH from './morph.json';
import VCAMS from './vcams.json';

// [smile, browUp, browDown, smirk, frown] per line
const MOOD: Record<number, number[]> = {
  0: [0.2, 0.7, 0, 0.2, 0], 1: [0.35, 0.6, 0, 0.3, 0], 3: [0.1, 0.5, 0.2, 0, 0.1], 5: [0.4, 0.6, 0, 0.2, 0],
  6: [0.5, 0.6, 0, 0.3, 0], 7: [0.45, 0.3, 0, 0.3, 0], 9: [0.3, 0.6, 0, 0.2, 0], 10: [0.35, 0.5, 0, 0.3, 0],
  11: [0.2, 0.6, 0, 0.1, 0], 13: [0.3, 0.7, 0, 0.3, 0], 17: [0.55, 0.4, 0, 0.3, 0], 18: [0.6, 0.45, 0, 0.35, 0],
};
const P = makePerf(DATA as any, MORPH as any, {mood: MOOD});
export const BH_TOTAL = (DATA as any).total as number;
const L = P.L as any[];
const LIGHT: Record<string, {gain: number; cool: number; warm: number}> = {
  lib: {gain: 0.9, cool: 0, warm: 1.15}, cab: {gain: 0.85, cool: 0.5, warm: 1.2},
};
const W = 1920, H = 1080;

export const BhAvir: React.FC<{cut?: boolean; shock?: boolean}> = ({cut = false, shock = false}) => {
  const {t, frame} = useT();
  const face0 = P.faceAt(t, frame);
  const face = shock ? {...face0, jawOpen: 0.42, mouthFunnel: 0.3, mouthSmileLeft: 0, mouthSmileRight: 0, browInnerUp: 1, browOuterUpLeft: 0.9,
    browOuterUpRight: 0.9, eyeWideLeft: 0.9, eyeWideRight: 0.9, eyeBlinkLeft: 0, eyeBlinkRight: 0, eyeSquintLeft: 0, eyeSquintRight: 0} : face0;
  const li = Math.max(0, P.lineAt(t)); const loc = L[li].loc as string; const key = `${loc}_close`;
  const cam = (VCAMS as any)[key]; const light = LIGHT[loc];
  const ls = L[li].start, le = L[li].start + L[li].dur + 0.3;
  const k = Math.max(0, Math.min(1, (t - ls) / Math.max(1, le - ls)));
  const z = 1.0 + 0.06 * (1 - Math.pow(1 - k, 2));            // slow push-in per line
  const ox = 0.5, oy = 0.38;
  const plate: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: W, height: H, transform: `scale(${z})`, transformOrigin: `${ox * 100}% ${oy * 100}%`};
  return (
    <AbsoluteFill style={{background: cut ? 'transparent' : '#000', overflow: 'hidden'}}>
      {!cut && <Img src={staticFile(`bh/plates/bg_${key}.png`)} style={plate} />}
      <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, preserveDrawingBuffer: true}}>
        <AvirLights premium gain={light.gain} cool={light.cool} warm={light.warm} />
        <AvirLayer t={t} cam={cam} view={{z, ox, oy}} poses={P.posesAt(t, frame)} face={face} perf={P.perfAt(t, frame)} lens={cam.pos} />
      </ThreeCanvas>
      {!cut && <Img src={staticFile(`bh/plates/fg_${key}.png`)} style={plate} />}
    </AbsoluteFill>
  );
};

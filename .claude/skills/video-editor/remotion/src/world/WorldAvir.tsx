// Reel 11 ("Avir World"): Avir presents his own game from the library lounge and the poolside cabana (rooms are never mentioned).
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
  0: [0.6, 0.75, 0, 0.35, 0], 1: [0.5, 0.5, 0, 0.3, 0], 2: [0.55, 0.55, 0, 0.35, 0], 3: [0.5, 0.45, 0, 0.3, 0],
  4: [0.6, 0.4, 0, 0.3, 0], 5: [0.7, 0.8, 0, 0.4, 0], 6: [0.55, 0.6, 0, 0.3, 0], 7: [0.6, 0.75, 0, 0.35, 0], 8: [0.5, 0.5, 0, 0.3, 0],
};
const GLANCE: Record<number, [number, number]> = {1: [0.0, 0.35], 2: [0.0, 0.35], 3: [0.0, 0.35], 4: [0.0, 0.35], 6: [0.0, 0.35], 7: [0.0, 0.35]};   // looks up at the gameplay card
const P = makePerf(DATA as any, MORPH as any, {mood: MOOD, glance: GLANCE});
export const WORLD_TOTAL = (DATA as any).total as number;
const L = P.L as any[];

const LIGHT: Record<string, {gain: number; cool: number; warm: number}> = {
  bed: {gain: 0.95, cool: 0.1, warm: 1.15}, night: {gain: 0.6, cool: 0.35, warm: 1.35}, studio: {gain: 1.0, cool: 0, warm: 1.0},
  liv: {gain: 0.95, cool: 0, warm: 1.1}, jho: {gain: 0.8, cool: 0.6, warm: 1.25},
  lib: {gain: 0.9, cool: 0, warm: 1.15}, cab: {gain: 0.85, cool: 0.5, warm: 1.2}, fam: {gain: 0.95, cool: 0.1, warm: 1.05},
};
const shotOf = (i: number) => {
  const l = L[i]; const key = l.vshot === 'night' ? 'bed_night' : `${l.loc}_${l.vshot}`;
  return {key, cam: (VCAMS as any)[key], light: LIGHT[l.vshot === 'night' ? 'night' : l.loc]};
};

// props for thumbnail stills: cut = no room plates (transparent PNG), shock = wide-eyed, mouth open, brows up
export const WorldAvir: React.FC<{cut?: boolean; shock?: boolean}> = ({cut = false, shock = false}) => {
  const {t, frame} = useT();
  const face0 = P.faceAt(t, frame);
  const face = shock ? {...face0, jawOpen: 0.42, mouthFunnel: 0.3, mouthSmileLeft: 0, mouthSmileRight: 0, browInnerUp: 1, browOuterUpLeft: 0.9,
    browOuterUpRight: 0.9, eyeWideLeft: 0.9, eyeWideRight: 0.9, eyeBlinkLeft: 0, eyeBlinkRight: 0, eyeSquintLeft: 0, eyeSquintRight: 0} : face0;
  const li = Math.max(0, P.lineAt(t)); const sh = shotOf(li);
  const ls = L[li].start, le = L[li].start + L[li].dur + (L[li].gap ?? 0.4);
  const k = Math.max(0, Math.min(1, (t - ls) / Math.max(1, le - ls)));
  const z = 1.0 + 0.05 * (1 - Math.pow(1 - k, 2));            // slow push-in per line
  const ox = 0.5, oy = 0.36;
  const plate: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${z})`, transformOrigin: `${ox * 100}% ${oy * 100}%`};
  return (
    <AbsoluteFill style={{background: cut ? 'transparent' : '#000', overflow: 'hidden'}}>
      {!cut && <Img src={staticFile(`din/plates/bg_${sh.key}.png`)} style={plate} />}
      <ThreeCanvas width={1080} height={1920} gl={{antialias: true, alpha: true, preserveDrawingBuffer: true}}>
        <AvirLights premium gain={sh.light.gain} cool={sh.light.cool} warm={sh.light.warm} />
        <AvirLayer t={t} cam={sh.cam} view={{z, ox, oy}} poses={P.posesAt(t, frame)} face={face} perf={P.perfAt(t, frame)} lens={sh.cam.pos} />
      </ThreeCanvas>
      {!cut && <Img src={staticFile(`din/plates/fg_${sh.key}.png`)} style={plate} />}
    </AbsoluteFill>
  );
};

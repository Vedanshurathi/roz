// Avir in his transit world: seated on a platform bench at the "Avir Chowk" metro station or the "Avir Nagar" railway
// station. Plates from host3d/transit3d.py plates (bg_<world>_<shot>.png portrait, *_land.png landscape, cams.json).
// The voice/acting data is a placeholder (the black hole video) until a transit episode has its own timeline.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {AvirLayer, AvirLights} from '../ep1/Avir';
import {makePerf} from '../ep1/perfcore';
import {useT} from '../ep1/ui';
import DATA from '../bh/data.json';
import MORPH from '../bh/morph.json';
import VCAMS from './vcams.json';

const P = makePerf(DATA as any, MORPH as any, {});
export const TRANSIT_TOTAL = 12;
const LIGHT: Record<string, {gain: number; cool: number; warm: number}> = {
  metro: {gain: 0.95, cool: 0.45, warm: 0.95}, rail: {gain: 1.0, cool: 0.25, warm: 1.12},
};

export const TransitAvir: React.FC<{world?: 'metro' | 'rail'; shot?: 'close' | 'med'; at?: number; quiet?: boolean}> = ({world = 'metro', shot = 'close', at = 10, quiet = false}) => {
  const {width, height} = useVideoConfig(); const land = width > height;
  const {frame} = useT(); const t = at + frame / 24;
  const key = `${world}_${shot}`; const cam = (VCAMS as any)[key]; const light = LIGHT[world];
  const z = 1.0 + 0.04 * Math.min(1, frame / 240), ox = 0.5, oy = land ? 0.38 : 0.36;
  const plate: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width, height, transform: `scale(${z})`, transformOrigin: `${ox * 100}% ${oy * 100}%`};
  const sfx = land ? '_land' : '';
  const f24 = Math.round(t * 24); const face0 = P.faceAt(t, f24) as Record<string, number>;
  const face = quiet ? Object.fromEntries(Object.entries(face0).map(([k, v]) => [k, /^(jaw|mouth)/.test(k) && !/Smile/.test(k) ? 0 : v])) : face0;   // silent preview: lips closed
  const plateFx = world === 'rail' ? 'brightness(1.22) saturate(1.05)' : 'none';   // the shed shades the railway plate
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <Img src={staticFile(`transit/plates/bg_${key}${sfx}.png`)} style={{...plate, filter: plateFx}} />
      <ThreeCanvas width={width} height={height} gl={{antialias: true, alpha: true, preserveDrawingBuffer: true}}>
        <AvirLights premium gain={light.gain} cool={light.cool} warm={light.warm} />
        <AvirLayer t={t} cam={cam} view={{z, ox, oy}} poses={P.posesAt(t, Math.round(t * 24))} face={face as any}
          perf={P.perfAt(t, Math.round(t * 24))} lens={cam.pos} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

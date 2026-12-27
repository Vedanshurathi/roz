import React from 'react';
import {Composition} from 'remotion';
import {Title} from './Title';
import {Room} from './room/Room';
import {Film} from './room/Film';
import {Diwali} from './room/Diwali';
import {Pilot} from './anime/Pilot';
import PILOT from './anime/pilot-timeline.json';
import {HostTest} from './host/HostTest';
import {AlignTest} from './ep1/AlignTest';
import {Ep1, EP1_TOTAL} from './ep1/Ep1';
import {Thumb} from './ep1/Thumb';
import {Cover} from './ep1/Cover';
import {Reel2Avir, REEL2_TOTAL} from './reel2/Reel2Avir';
import {Reel3Avir, REEL3_TOTAL} from './reel3/Reel3Avir';
import {Reel3Cover} from './reel3/Reel3Cover';
import {SpeakTest, SPEAK_TOTAL} from './speak/SpeakTest';
import {Ep2Avir, EP2_TOTAL} from './ep2/Ep2Avir';
import {Ep2Thumb} from './ep2/Ep2Thumb';
import {DinAvir, DIN_TOTAL} from './din/DinAvir';
import {PromptAvir, PROMPT_TOTAL} from './prompt/PromptAvir';
import {NewsAvir, NEWS_TOTAL} from './news/NewsAvir';
import {MapsAvir, MAPS_TOTAL} from './maps/MapsAvir';
import {UpiAvir, UPI_TOTAL} from './upi/UpiAvir';
import {WaAvir, WA_TOTAL} from './wa/WaAvir';
import {GpsAvir, GPS_TOTAL} from './gps/GpsAvir';
import {WorldAvir, WORLD_TOTAL} from './world/WorldAvir';
import {BhAvir, BH_TOTAL} from './bh/BhAvir';
import {TransitAvir, TRANSIT_TOTAL} from './transit/TransitAvir';
import {Bench} from './ep1/Bench';
import {Short, SHORTS} from './ep1/Short';

const DIWALI = {"lines": [{"text": "Is Diwali, ek diya jalao…", "start": 0.9, "end": 2.908}, {"text": "Par sirf apne ghar mein nahi.", "start": 3.458, "end": 5.555}, {"text": "Gaon ki us chhoti dukaan mein bhi, jo saal bhar aapka intezaar karti hai.", "start": 6.055, "end": 11.08}, {"text": "Is baar mithai, diye aur gifts — local se kharido.", "start": 11.58, "end": 14.899}, {"text": "Kyunki jab unka ghar roshan hota hai…", "start": 15.449, "end": 17.927}, {"text": "Tabhi poora Bharat jagmagata hai.", "start": 18.377, "end": 20.893}, {"text": "Happy Diwali — Vedanshu aur RozBazaar ki taraf se.", "start": 21.593, "end": 25.07}, {"text": "Comment mein ek diya bhejo.", "start": 25.57, "end": 27.466}], "total": 29.666};

const ROOM = {"lines": [{"text": "Ye reel kisi editing app mein nahi bani.", "start": 0.8, "end": 3.352}, {"text": "Na koi editing app, na koi editor.", "start": 3.852, "end": 6.297}, {"text": "Aur sab poochte hain — tera secret kya hai?", "start": 6.847, "end": 9.297}, {"text": "Agar AI ko bas bolo, cool video bana do…", "start": 9.897, "end": 12.822}, {"text": "Toh milta hai bekaar result.", "start": 13.122, "end": 15.029}, {"text": "Aur ye milta hai, jab AI ko sahi tarike se sikhao.", "start": 15.629, "end": 18.997}, {"text": "Secret hai… CODE.", "start": 19.596, "end": 20.785}, {"text": "Camera, light, captions, music, sound — har frame code se.", "start": 21.385, "end": 24.959}, {"text": "Aur ye sab kiya, ek 15 saal ke founder ne.", "start": 25.559, "end": 28.414}, {"text": "Comment karo AI, aur main bataunga kaise.", "start": 28.964, "end": 31.644}], "total": 33.644};

export const Root: React.FC = () => (
  <>
    <Composition id="Title" component={Title} durationInFrames={90} fps={30} width={1080} height={1920}
      defaultProps={{words: ['BUILT', 'IN', '63 DAYS'], accent: '#7C4DFF'}} />
    <Composition id="Room" component={Room} durationInFrames={Math.ceil(ROOM.total * 30)} fps={30} width={1280} height={720}
      defaultProps={ROOM} />
    <Composition id="Film" component={Film} durationInFrames={Math.ceil(ROOM.total * 30)} fps={30} width={1280} height={720}
      defaultProps={ROOM} />
    <Composition id="Diwali" component={Diwali} durationInFrames={Math.ceil(DIWALI.total * 30)} fps={30} width={720} height={1280}
      defaultProps={DIWALI} />
    <Composition id="Pilot" component={Pilot} durationInFrames={Math.ceil(PILOT.total * 30)} fps={30} width={1080} height={1920}
      defaultProps={PILOT} />
    <Composition id="HostTest" component={HostTest} durationInFrames={261} fps={30} width={720} height={1280} />
    <Composition id="Ep1" component={Ep1} durationInFrames={Math.ceil(EP1_TOTAL * 24)} fps={24} width={1920} height={1080} />
    <Composition id="Thumb" component={Thumb} durationInFrames={1} fps={24} width={1280} height={720} defaultProps={{clip: 'SitSecret', at: 2.0}} />
    {(['startup', 'fellowship', 'founder'] as const).map((k) => (
      <Composition key={k} id={`Short-${k}`} component={Short} durationInFrames={Math.round((SHORTS[k].t1 - SHORTS[k].t0) * 24)} fps={24} width={1080} height={1920} defaultProps={{kind: k}} />
    ))}
    <Composition id="Bench" component={Bench} durationInFrames={144} fps={24} width={1920} height={1080} />
    <Composition id="Cover" component={Cover} durationInFrames={1} fps={24} width={1080} height={1920} defaultProps={{kind: 'startup' as const}} />
    <Composition id="Ep2Thumb" component={Ep2Thumb} durationInFrames={1} fps={24} width={1280} height={720} />
    <Composition id="Ep2Avir" component={Ep2Avir} durationInFrames={Math.ceil(EP2_TOTAL * 24)} fps={24} width={1920} height={1080} />
    <Composition id="SpeakTest" component={SpeakTest} durationInFrames={Math.ceil(SPEAK_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="Reel3Cover" component={Reel3Cover} durationInFrames={1} fps={24} width={1080} height={1920} />
    <Composition id="NewsAvir" component={NewsAvir} durationInFrames={Math.ceil(NEWS_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="MapsAvir" component={MapsAvir} durationInFrames={Math.ceil(MAPS_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="UpiAvir" component={UpiAvir} durationInFrames={Math.ceil(UPI_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="WaAvir" component={WaAvir} durationInFrames={Math.ceil(WA_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="GpsAvir" component={GpsAvir} durationInFrames={Math.ceil(GPS_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="WorldAvir" component={WorldAvir} durationInFrames={Math.ceil(WORLD_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="BhAvir" component={BhAvir} durationInFrames={Math.ceil(BH_TOTAL * 24)} fps={24} width={1920} height={1080} />
    <Composition id="TransitAvirV" component={TransitAvir} durationInFrames={TRANSIT_TOTAL * 24} fps={24} width={1080} height={1920} defaultProps={{world: 'metro' as const, shot: 'close' as const, at: 10}} />
    <Composition id="TransitAvirH" component={TransitAvir} durationInFrames={TRANSIT_TOTAL * 24} fps={24} width={1920} height={1080} defaultProps={{world: 'metro' as const, shot: 'close' as const, at: 10}} />
    <Composition id="PromptAvir" component={PromptAvir} durationInFrames={Math.ceil(PROMPT_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="DinAvir" component={DinAvir} durationInFrames={Math.ceil(DIN_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="Reel3Avir" component={Reel3Avir} durationInFrames={Math.ceil(REEL3_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="Reel2Avir" component={Reel2Avir} durationInFrames={Math.ceil(REEL2_TOTAL * 24)} fps={24} width={1080} height={1920} />
    <Composition id="AlignTest" component={AlignTest} durationInFrames={10} fps={24} width={1920} height={1080}
      defaultProps={{cam: 'medium' as const, clip: 'SitTalkBoth', at: 2.5}} />
  </>
);

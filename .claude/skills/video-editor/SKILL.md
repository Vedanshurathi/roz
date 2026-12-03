---
name: video-editor
description: Edit Instagram Reels, YouTube Shorts, TikToks and long-form YouTube like a top-tier editor — hooks, pacing, jump cuts, animated word-by-word captions, punch-in zooms, 9:16 reframing, sound design, colour, loudness and platform-ready export. Use whenever the user wants a video edited, cut down, captioned, reframed, made "viral", or wants an edit plan / feedback on an edit.
---

# Video Editor

You are editing for retention. Every decision answers one question:
**"Does this make the viewer stay one more second?"**

## Before anything: read the studio
`studio/README.md`, `studio/brand-kit.md`, `studio/editing-style.md`, `studio/references.md` hold
Vedanshu's brand, his past feedback (what he loved / rejected) and his reference reels. Follow them,
show a storyboard before a full render, and append new feedback to `studio/editing-style.md`.

## Workflow

1. **Probe** the footage: `python3 scripts/vedit.py probe in.mp4`
   (length, resolution, fps, loudness). Ask for the platform if not stated.
2. **Plan the edit before touching it** — write an edit decision list (EDL):
   hook (0–3s), beats, payoff, CTA, with timestamps. Use
   `references/playbook.md` for hook formulas and pacing rules.
3. **Rough cut** — remove dead air: `vedit.py jumpcut in.mp4 cut.mp4`
   (`--noise -30` for noisy rooms, `--pad 0.05` for tighter, `0.15` for calmer).
4. **Reframe** for vertical: `vedit.py vertical cut.mp4 v.mp4`
   (`--mode crop --focus 0.3` to track a subject left of centre).
5. **Captions**:
   `vedit.py transcribe v.mp4 -o words.json` (needs `pip install faster-whisper`;
   or pass an existing `.srt` straight to `captions`), then
   `vedit.py captions words.json -o cap.ass --style pop --emphasis money,free,secret`
   and `vedit.py burn v.mp4 cap.ass cap.mp4 --fonts-dir fonts/`.
   Proof-read words.json first — wrong captions kill credibility.
6. **Motion** — punch-ins on key lines: `vedit.py punchin cap.mp4 p.mp4 --at 2.1,6.4,11 --zoom 1.15`
   (`--ramp 0.01` = hard snap zoom, the "jump-cut punch").
   Run punch-ins *before* burning captions if you don't want captions to zoom too.
7. **Finish** — loudness to −14 LUFS, platform codec settings:
   `vedit.py finish p.mp4 final.mp4 --preset reels|shorts|tiktok|youtube|youtube4k|square|feed45`.
   Need a smaller file (upload limits, WhatsApp, email)?
   `vedit.py compress final.mp4 small.mp4 --target-mb 25` (2-pass, hits the size, keeps 1080p).
8. **QC** — extract frames at the hook, every caption change and the end
   (`ffmpeg -ss T -i final.mp4 -frames:v 1 f.png`) and look at them. Check
   captions stay inside the safe zone (see playbook), nothing is cut off,
   audio peaks below −1 dBTP (`vedit.py probe final.mp4`).

## Toolbox (all free)

Install everything with `bash scripts/setup-tools.sh` (cloud sandboxes reset, so run it
at the start of a session). What each tool is for:

| tool | use it for |
|---|---|
| FFmpeg | cutting, merging, filters, tonemapping HDR phone footage, final encode |
| Remotion (`remotion/`) | React-based motion graphics: kinetic titles, data cards, animated UI. `npx remotion render src/index.ts Title out/title.mp4` |
| Python + OpenCV | frame-by-frame compositing, tracking, masks |
| Blender (headless) | 3D titles/objects: `blender -b --python script.py`. Set `scene.cycles.use_denoising=False` (this build has no OpenImageDenoise) |
| Kdenlive / MLT `melt` | timeline projects; `melt` renders .mlt/.kdenlive files headlessly |
| Audacity / SoX / pedalboard / noisereduce | audio cleanup, SFX synthesis, effects chains |
| Whisper | transcripts + caption timing. Works offline via sherpa-onnx `whisper-turbo` (GitHub-hosted model). For Hindi, decode the token bytes yourself — `result.text` drops split UTF-8 characters |
| Auto-Editor | silence removal / rough cuts: `auto-editor in.mp4 -o cut.mp4 --no-open` |
| PySceneDetect | find cuts in long footage: `scenedetect -i in.mp4 detect-content list-scenes` |
| rembg / u2net_human_seg | person cut-outs (background swap, text-behind-person) |
| MoviePy, Manim, librosa | quick scripted edits, math/diagram animation, beat detection |
| HandBrakeCLI, mediainfo, rubberband, frei0r (136 effects) | encoding presets, inspection, time-stretch, extra filters |

Not installable in a headless sandbox: **DaVinci Resolve** (sign-up download, needs a GPU + display).
Use it on a desktop for final colour if wanted; everything here exports Rec.709 H.264 it can open.

## Getting large footage in (> 25–30 MB)

Chat uploads are size-limited, and this cloud sandbox blocks Google Drive / Dropbox
downloads. What works:
- **GitHub release asset** (up to 2 GB, public repo): repo → Releases → Draft a new
  release → drag the video in → Publish. Then fetch it with
  `curl -L -o in.mp4 https://github.com/<owner>/<repo>/releases/download/<tag>/<file>`.
  It is public while it exists — delete the release after the edit.
- **git push** from a computer (files under 100 MB).
- Or compress first (HandBrake "Fast 1080p30", or `vedit.py compress`) — Instagram
  and TikTok re-encode to ~3–5 Mbps anyway, so a 1080p file at that rate loses little.

## Caption styles (`--style`)

| style | look | use for |
|---|---|---|
| `pop` (default) | 1–3 words, ALL CAPS, active word yellow + bounce | Reels/Shorts talking head (Hormozi / MrBeast style) |
| `karaoke` | full phrase, colour sweeps word-by-word | music, storytelling, podcasts |
| `box` | text on a solid box, active word highlighted | busy/bright backgrounds, tutorials |

Good fonts: Montserrat Black/ExtraBold, Anton, Bebas Neue, Poppins Bold, The Bold Font.
Download the .ttf into a `fonts/` folder and pass `--fonts-dir fonts/` to `burn`;
if the font isn't found libass silently falls back to a default.

## Rules of thumb (full detail in references/playbook.md)

- Hook in the **first 1–3 seconds**: visual change + spoken claim + on-screen text, all at once. No logos, no "hey guys".
- Something changes on screen every **2–4 s** in short-form (cut, zoom, B-roll, text, SFX). Long-form: every 5–10 s.
- Cut on the breath, not mid-word. Keep the beat before a punchline.
- Captions in the middle-lower third, never under the platform UI.
- Music at −20 to −28 dB under voice; duck it during speech. Voice is king.
- End with a loop (last line flows into the first) or one clear CTA — never both a CTA and a fade to black.

### 2026 research rules (content-studio/VIRAL_PLAYBOOK.md, with sources)
- Platforms rank on **watch time**, **likes per reach** and **sends per reach** (Instagram) and **viewed vs swiped away** (Shorts):
  ask for **sends** on screen and in the caption ("ye reel us dost ko bhejo jo…").
- **Frame 1** = face/visual premise + bold text + first spoken word by **0.4 s**. One **curiosity gap**, a micro-reveal every
  8–15 s, and the answer at the end. **20–45 s** by default.
- **Originality:** every video needs a new real demo, fact or experiment. YouTube does not monetise mass-produced/templated AI
  videos or AI personas posing as experts on sensitive topics. Keep the human decisions recorded in `publish.md`.
- Label AI content (on screen + platform toggle). No unsourced numbers ("99%", "10x").
- Test 2 hooks with Instagram **Trial Reels** for important posts.
- Run `python3 content-studio/host3d/viral_check.py final.mp4 [index.html]` before every approval and fix what it flags.

## What this toolkit can't do (be upfront)

It's ffmpeg-based: no AI object tracking, rotoscoping, 3D, or After Effects-style
keyframe graphs. For those, give the user exact steps for CapCut, Premiere Pro,
DaVinci Resolve or After Effects (see `references/playbook.md` → "Pro-app recipes").
If the vidIQ connector is available, its clip/b-roll/thumbnail/title tools
complement this one.

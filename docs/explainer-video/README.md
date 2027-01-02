# RozBazaar customer explainer video (5 min, 1920×1080, Hindi)

Made 22 Dec 2026. The video is built from code: an animated HTML page (`stage.html`) is drawn frame by frame
in Playwright, and ffmpeg joins the frames with the audio.

- 14 scenes, 298 s in total. The scene text and timing are in `scenes.json`.
- The avatar is **Rozi**, a cartoon presenter drawn in SVG. Her mouth follows the loudness of the voice.
- The cartoon RozBazaar tempo is drawn in SVG too. The real tempo photo is `docs/pitch-deck/assets/tempo.jpg`.
- Voice: ElevenLabs, voice **Gauri – Friendly, Clear & Convincing** (`eBGZ6ogyEfEpTLS0qE9E`), model `eleven_v4`.
- The background music and sound effects are synthesized by `prep.py`, so there are no licence issues.

## Voice status

`vo/` holds s01, s02, s03, s04, s06, s09, s10 and s11.

**Missing:** s05 (home), s07 (voice order), s08 (basket), s12 (door), s13 (gali + WhatsApp) and s14 (outro).
ElevenLabs disabled free-tier access on the account ("unusual activity") while these were being made. Those scenes
currently show captions with music only.

To finish the video:

1. Generate the missing lines with the same voice. The text is in `scenes.json`; you can add the ElevenLabs tags
   `[excited]` / `[warmly]` if you like.
2. Save them as `vo/s05.mp3` and so on.
3. Rebuild. The scene lengths stay the same, so nothing else changes.

## Rebuild (cloud workspace)

```bash
W=/tmp/vid; mkdir -p $W/a/i && cp -r docs/explainer-video/* $W/ && cd $W
cp mock/ph-*.png a/
cp ~/roz/docs/pitch-deck/assets/{tempo.jpg,f-card-hi.jpg,logo-mark.png} a/
cp ~/roz/android-app/store-listing/play-icon-512.png a/
cp ~/roz/customer/img/items/*.webp a/i/
Q=~/roz/customer/img/q
cp $Q/c-p6-*.webp a/i/q-tomato.webp; cp $Q/c-p7-*.webp a/i/q-okra.webp; cp $Q/c-p12-*.webp a/i/q-dhaniya.webp
# w-desk.jpg = a 1000×625 screenshot of the desktop site
npm i @fontsource-variable/noto-sans-devanagari @fontsource-variable/sora
F=node_modules/@fontsource-variable
cp $F/noto-sans-devanagari/files/noto-sans-devanagari-devanagari-wght-normal.woff2 a/deva.woff2
cp $F/noto-sans-devanagari/files/noto-sans-devanagari-latin-wght-normal.woff2 a/deva-lat.woff2
cp $F/sora/files/sora-latin-wght-normal.woff2 a/sora.woff2
./build.sh   # needs python3 + numpy, node + playwright, ffmpeg. About 12 minutes on 4 cores.
```

Preview single frames: `node shot.js 12 140 296` (saves the images in `chk/`).

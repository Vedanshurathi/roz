# Long video 1 — "Black hole mein gire toh?" — publish package (NOT posted; needs the owner's approval)

Format: YouTube long video, 16:9, 1920x1080, ~3:02. Presenter: Avir (AI-generated virtual creator, disclosed on screen).

## YouTube

**Title (pick one):**
1. Black Hole Mein Gire Toh Kya Hoga? 😱 (NASA Simulation Explained)
2. Black Hole Mein Giroge Toh Dost Ko Tum JAME Hue Dikhoge 🥶
3. Black Hole Ke Andar Kya Hai? Sach Koi Nahi Jaanta 🤯

**Description:**
Black hole mein gir gaye… toh tumhare dost ko tum hamesha ke liye kinaare pe JAME hue dikhoge 🥶
Tumhare saath kya hoga? Time slow, body noodle 🍝 aur andar… koi nahi jaanta.

⏱️ Chapters
0:00 Black hole mein gire toh?
0:17 Black hole hai kya?
0:34 2019: black hole ki PEHLI photo 📸
1:11 Sabse paas wala black hole + LIGO ne takkar suni
1:41 Ab chalo ANDAR 🚀 (time slow, frozen stars)
2:08 Spaghettification 🍝
2:35 Sun black hole ban jaaye toh? ☀️
2:51 Tum jaoge? 👇

Sources:
- NASA — What happens when something gets too close to a black hole? https://science.nasa.gov/universe/black-holes/what-happens-when-something-gets-too-close-to-a-black-hole/
- NASA — black hole visualization (2024) https://science.nasa.gov/universe/black-holes/new-nasa-black-hole-visualization-takes-viewers-beyond-the-brink/
- NASA — 10 questions about black holes https://science.nasa.gov/universe/black-holes/10-questions-you-might-have-about-black-holes/
- NASA — What is a black hole? https://www.nasa.gov/learning-resources/what-is-a-black-hole/
- Event Horizon Telescope — M87 (2019) https://arxiv.org/abs/1906.11238 · Sgr A* (2022) https://arxiv.org/abs/2311.08680 · data on hard drives https://arxiv.org/abs/1910.10193
- Gaia BH1 (CfA Harvard) https://cfa.harvard.edu/index.php/news/astronomers-discover-closest-black-hole-earth
- LIGO GW150914 https://www.ligo.caltech.edu/detection

🤖 Avir is an AI-generated virtual creator. 3D animations are illustrations, not real footage.
Voice: AI text-to-speech (Kokoro, open-source).

#blackhole #space #science

**Tags:** black hole, black hole mein gire toh, black hole hindi, black hole explained, black hole ke andar kya hai, spaghettification,
time dilation, frozen stars, event horizon, NASA black hole simulation, first black hole photo, M87, LIGO, space facts hindi, science hindi, Avir

**Pinned comment:**
Sach batao 👇 Tum black hole mein jaoge? HAAN 🚀 ya NAA 😱
(Aur us dost ko bhejo jo space ka deewana hai 😂)

**Settings:**
- Altered or synthetic content: **Yes** (AI presenter, AI voice, 3D animation).
- Made for kids: No · Category: Science & Technology · Language: Hindi · Captions: upload the .srt (Hinglish).
- Thumbnail: thumb_master.png (1280x720). End screen: subscribe + latest Short. Add to playlist "Crazy Science".

## Instagram (optional)
16:9 does not fill the feed; if posted, use it as a Reel with the 1080x1920 cover, or post a 9:16 cut later.

## Before posting / monetising
- Voice: Kokoro (Apache-2.0, open source, free for commercial use) — Avir's original voice from EP001. Not ElevenLabs.
  Can be swapped for the ElevenLabs "Mayank" voice after the credit reset (~3 Jan 2027); the edit re-times automatically.
- The source pages (NASA/EHT/Caltech) could not be opened from the build machine; numbers come from search results of those
  pages — check them once before posting.
- Nothing has been posted or scheduled.

## Render notes (27 Dec 2026)
- Final: 1920x1080, 24 fps, 3:02, −14.4 LUFS, true peak −4.0 dBTP. viral_check: all pass except "Length" (a Shorts rule;
  this is a long video). Avir on screen ~58 s (library armchair, then the poolside cabana from chapter 3), 3D for the rest.
- Captions file: `captions_hinglish.srt` (upload in YouTube Studio → Subtitles).

## Build notes
- 3D: `host3d/bh3d.py` (15 clips). Voice + lip-sync: `build_timeline.py` (Kokoro hm_psi, speed 1.08–1.12).
- Plates: `host3d/day_plates.py --w 1920 --land` (lib_close, cab_close). Avir: Remotion `BhAvir` (only the frames on screen).
- Cut list + overlays: `host3d/bh_edit.py`; base picture: `host3d/bh_base.py`; audio: `reel3_audio.py`; thumbnail: `host3d/bh_master_thumb.py`.

# Reel 10: "GPS: Einstein ka raaz" (approval package, NOT published)

About 40 s, 1080x1920, Hinglish. Voice: ElevenLabs "Mayank" (eleven_v4), one take (562 credits — the free-tier balance is now ~10).
Structure: 3D hook (a red pin drifts 10 km from your blue dot, then space: Earth + GPS satellites) → Avir asks how the phone knows
→ split screen: 3D on top (satellites broadcast "I'm here + time", phone only listens, 4 distances meet, satellite clock +38 µs/day,
corrected) with Avir below (library lounge + poolside cabana, not mentioned) → send ask + comment ask.
**Turn on YouTube's "Altered or synthetic content" and Instagram's "AI info" label.** The hook is labelled "3D animation" on screen.

## Facts used and sources (checked 24 Dec 2026)
1. GPS satellites fly in medium Earth orbit at about 20,200 km and circle the Earth twice a day; they transmit one-way signals with
   their position and the time; receivers compute position from them (the phone does not transmit to the satellites).
   - https://www.gps.gov/systems/gps/space · https://www.gps.gov/gps
2. A position fix uses distances to at least four satellites (three for position, the fourth fixes the receiver's clock).
   - https://www.mathworks.com/help/satcom/gs/gps-and-how-it-works.html · https://electronics.howstuffworks.com/gps.htm
3. Relativity: the satellite clocks gain ~45 µs/day (gravity) and lose ~7 µs/day (speed) = ~38 µs/day fast; uncorrected that is
   roughly 10–11 km of position error per day, so the clocks are set to tick slower before launch.
   - https://physicstoday.aip.org/features/relativity-and-the-global-positioning-system (Physics Today)
   - https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps (Ohio State)
The reel says "karib 10 km" / "roz 10 km ki galti" (sources give 10–11 km). gps.gov could not be opened from the build machine;
wording comes from search results — please open the gps.gov link once before posting.

## YouTube Shorts (no #shorts)
Title: Einstein Na Hote Toh GPS Roz 10 KM Galat 🤯 Phone Ka Asli Raaz!

Description:
Einstein na hote toh tumhara Maps roz ~10 km galat batata 🤯
Kyun? Satellite ki ghadi har din 38 microseconds TEZ chalti hai ⏰🛰️

👂 Phone satellites ko kuch nahi bhejta, sirf SUNTA hai!
📍 4 satellites ki doori = tumhari location

📤 Us dost ko bhejo jo bolta hai "Physics kis kaam ki?"

🎬 3D animation · 🤖 AI creator · 🎙️ Voice: ElevenLabs · Source: gps.gov, Physics Today
#GPS #Physics #TechFacts

Tags: gps, how gps works, gps kaise kaam karta hai, gps einstein, relativity gps, einstein relativity, gps satellite, gps time,
38 microseconds, google maps gps, phone location kaise pata chalta hai, physics facts hindi, science facts hindi, tech facts hindi,
how it works hindi, 3d animation, unfiltered avir

Pinned comment: Ye pata tha ki phone satellites ko kuch bhejta hi nahi? 👂 HAAN ya NAHI 👇
Settings: Altered or synthetic content → Yes · Audience: not made for kids · Category: Science & Technology · Language: Hindi ·
Comments on · Remixing allowed · Post 6–9 pm IST.
Thumbnail: thumb_master.png (`host3d/gps_master_thumb.py`).

## Instagram Reel caption
Einstein na hote toh Maps roz 10 km GALAT 🤯🛰️

Satellite ki ghadi har din 38 microseconds TEZ ⏰
Phone kuch bhejta nahi, sirf SUNTA hai 👂
4 satellites ki doori = tumhari location 📍

📤 Us dost ko bhejo jo bolta hai "Physics kis kaam ki?" 😂
💬 Ye pata tha? HAAN / NAHI

🎬 3D animation · 🤖 AI creator · Source: gps.gov, Physics Today
#GPS #Physics #TechFacts #ScienceInHindi #Einstein

Alt text: 3D animation of a map pin drifting 10 km off, then Earth with GPS satellites sending signals to a phone; Avir, an AI
creator, explains that satellite clocks run 38 microseconds a day fast because of relativity and are corrected.

## Before posting / monetising
- Voice: ElevenLabs **free tier** (no commercial licence, attribution required). Credits are used up until the monthly reset
  (~3 Jan 2027); upgrade or wait before the next voiced reel.

## Render notes (24 Dec 2026)
- Final: 1080x1920, 39.6 s, −14.5 LUFS, true peak −4.0 dBTP. viral_check 26/26.
- New container: Avir rebuilt from the owner's avatar.zip (`host3d/avir_mp_rig.py`), plates lib_close + cab_close re-rendered
  (`host3d/day_plates.py`); fonts + GSAP now kept in `content-studio/assets/`.
- 3D: `host3d/gps3d.py`. Edit: `host3d/gps_edit.py`. Thumbnail: `host3d/gps_master_thumb.py`.

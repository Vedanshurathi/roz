# Reel 7: "Google Maps ko traffic kaise pata?" (approval package, NOT published)

About 55 s, 1080x1920, Hinglish. Voice: ElevenLabs "Mayank" (eleven_v4), one take re-cut into a new order (no extra credits).
Structure: 3D recreation of the 2020 "99 phones in a handcart" art project (hook) → Avir asks the question → split screen:
3D city explainer on top, Avir below (living room, swing area, bedroom; the room changes are not mentioned) → 3 "raaz" → send ask +
comment ask → "kahin thela to nahi?" loops into the hook.
**Turn on YouTube's "Altered or synthetic content" and Instagram's "AI info" label.** The hook is labelled "3D recreation" on screen.

## Facts used and sources (checked 16 Dec 2026)
1. **How Maps knows traffic (Google's own explanation):** aggregate location data from people navigating with Google Maps shows
   current traffic; historical traffic patterns for each road are combined with live data using machine learning to predict
   traffic 10, 20 or 50 minutes into a journey; authoritative data from local governments and incident reports from drivers
   (closures, construction, crashes) are also used.
   - https://blog.google/products/maps/google-maps-101-how-ai-helps-predict-traffic-and-determine-routes/ (read directly)
2. **The handcart (hook):** in early 2020 Berlin artist Simon Weckert pulled 99 second-hand smartphones in a handcart, each running
   Google Maps navigation, slowly down streets; Google Maps showed a traffic jam (red) on roads with no traffic. Google said it
   appreciated the creative use and that it helps make maps work better over time.
   - https://hyperallergic.com/541451/google-maps-hacks/
   - https://www.theregister.com/2020/02/03/google_maps_hack_cartful_phones/
   - https://www.irishtimes.com/news/world/europe/berlin-artist-hacks-google-maps-to-cause-fake-traffic-alert-1.4161745
   (Checked through search results from several outlets that agree; those sites could not be opened from the build machine.)
   The man in the 3D scene is a generic figure, not a likeness of the artist.

## YouTube Shorts
Title: 1 Aadmi + 99 Phones = FAKE Traffic Jam 🤯 | Google Maps Ko Traffic Kaise Pata? #shorts
Backup: Google Maps Ko Traffic Kaise Pata Chalta Hai? 🤔 3 Raaz (Hindi) #shorts

Description:
Ek aadmi ne sirf ek thele se Google Maps pe traffic jam bana diya 🤯
Berlin, 2020: 99 phones, ek thela, khaali sadak… aur Maps pe LAAL line!

Google Maps ko traffic kaise pata chalta hai? 3 raaz 👇
1️⃣ Tumhara phone: Maps chalane wale phones ki location aur speed (Google ke mutabik, sabka data mila ke) 📱
2️⃣ Purana data: roz is time sadak kaisi rehti hai + AI se agle 10, 20, 50 min ka andaaza 📊
3️⃣ Reports: logon ki reports + sarkari jaankari (rasta band, construction, accident) 🚧

💬 Comment karo: ye pata tha? HAAN ya NAHI
📤 Us dost ko bhejo jo Maps ke bina ghar se nahi nikalta 😂
🔔 Subscribe @unfilteredavir: tech ka sach, Hindi mein

Sources:
• Google Maps blog: https://blog.google/products/maps/google-maps-101-how-ai-helps-predict-traffic-and-determine-routes/
• Simon Weckert, "Google Maps Hacks" (2020): https://hyperallergic.com/541451/google-maps-hacks/

🎬 Hook is a 3D recreation.
🤖 Avir is an AI-generated virtual creator (AI character & voice).
🎙️ Voice: ElevenLabs

#shorts #GoogleMaps #TechInHindi

Tags: google maps, google maps traffic, how google maps works, google maps hindi, google maps hack, 99 phones google maps,
fake traffic jam, simon weckert, tech facts hindi, how it works hindi, ai traffic prediction, unfiltered avir

Pinned comment: Ye pata tha ki Maps tumhare phone se traffic samajhta hai? 👇 HAAN ya NAHI — aur agla "kaise kaam karta hai" kis cheez pe chahiye?

Settings: Altered or synthetic content → Yes · Audience: not made for kids · Category: Science & Technology · Language: Hindi
Thumbnail: upload cover.png ("1 AADMI + 99 PHONES = FAKE JAM 🤯").

## Instagram Reel caption
1 aadmi + 99 phones = FAKE traffic jam 🤯🛒

Berlin, 2020: ek artist ne 99 phones thele mein rakhe aur khaali sadak pe dheere dheere chalaye… Google Maps pe sadak LAAL ho gayi!

Maps ko traffic kaise pata chalta hai? 3 raaz 👇
1️⃣ Phones ki location + speed 📱
2️⃣ Purana data + AI prediction 📊
3️⃣ Reports: rasta band, construction, accident 🚧

💬 Ye pata tha? HAAN ya NAHI
📤 Us dost ko bhejo jo Maps ke bina ghar se nahi nikalta 😂

Sources: Google Maps blog; Simon Weckert "Google Maps Hacks" (2020). Hook = 3D recreation.
🤖 Avir is an AI-generated virtual creator.

#GoogleMaps #TechFacts #HowItWorks #TechInHindi #AIinHindi

Alt text: 3D animation of a man pulling a red handcart full of 99 glowing phones down an empty street while the road turns red
on a map, then Avir, an AI creator, explains how Google Maps uses phone location, past traffic data and reports.

## Before posting / monetising
- Voice was made on the ElevenLabs **free tier**: no commercial licence and attribution required. Upgrade or re-voice before monetising.

## Render notes (16 Dec 2026)
- Final: 1080x1920, 55.4 s, −14.6 LUFS, true peak −3.5 dBTP. viral_check 24/26 (WARN: length 55 s; one 3.2 s stretch at 50 s).
- 3D: `host3d/maps3d_street.py` (hook) and `host3d/maps3d_city.py` (explainer), Cycles CPU, 4 samples + fast OIDN.
  Avir: `MapsAvir` composition rendered with `render_stills_par.sh`. Edit: `host3d/maps_edit.py`. Cover: `host3d/maps_thumb.py`.
- Video files are not committed (repo rule); they live in the session scratchpad.

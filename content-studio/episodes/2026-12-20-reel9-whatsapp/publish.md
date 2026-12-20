# Reel 9: "Kya WhatsApp tumhare message padh sakta hai?" (approval package, NOT published)

About 49 s, 1080x1920, Hinglish. Voice: ElevenLabs "Mayank" (eleven_v4), one take (706 credits; word timings came with the speech).
Structure: 3D hook (chat message locked in a steel box, the server's scanner sees only "#@!%&"; then a red 6-digit code and a
shadowy hand: "par phir bhi account chori?") → Avir asks how the lock works → split screen: 3D on top (public + private keys,
message locked, server has no key, Dost's private key opens it), Avir below → account-safety card → send ask + comment ask.
Avir presents from two new spots: the library lounge armchair and the poolside cabana sofa (not mentioned in the reel).
**Turn on YouTube's "Altered or synthetic content" and Instagram's "AI info" label.** The hook is labelled "3D animation" on screen.

## Facts used and sources (checked 20 Dec 2026)
1. **End-to-end encryption:** WhatsApp has no ability to see the content of end-to-end encrypted messages or listen to calls;
   messages are protected by the Signal protocol before they leave the device. The whitepaper: the design prevents third parties
   and WhatsApp from having plaintext access to messages or calls.
   - https://faq.whatsapp.com/820124435853543 (About end-to-end encryption)
   - https://www.whatsapp.com/security/WhatsApp-Security-Whitepaper.pdf (v7, Sept 2023)
   The reel's "public key / private key / lock" picture is a simplified explanation (labelled "simplified" on screen).
2. **Account theft = the 6-digit code:** someone taking over an account needs the SMS verification code; never share it, even with
   friends or family; turn on two-step verification (Settings > Account > Two-step verification).
   - https://faq.whatsapp.com/479314433984258/ (Received verification code without requesting it)
Note: whatsapp.com pages could not be opened from the build machine; wording above comes from search results. Please open the two
FAQ links once before posting.

## YouTube Shorts (no #shorts)
Title: WhatsApp Bhi Tumhara Message NAHI Padh Sakta 🤯 Phir Account Chori Kaise?

Description:
Tumhara WhatsApp message… WhatsApp khud bhi nahi padh sakta 🔐
Par phir bhi roz accounts chori hote hain 😱

Asli raaz: 🔑 2 chaabiyan · 🔒 taala · 🖥️ server ko sirf "#@!%&" dikhta hai
⚠️ 6-digit code KISI ko mat do (dost ko bhi nahi) + Two-step verification ON karo

📤 Us dost ko bhejo jo sochta hai "WhatsApp sab padhta hai"

🎬 3D animation · 🤖 Avir is an AI-generated creator · 🎙️ Voice: ElevenLabs
Source: WhatsApp Help Center & Security Whitepaper

#WhatsApp #TechFacts #CyberSafety

Tags: whatsapp, whatsapp end to end encryption, whatsapp message kaun padh sakta hai, whatsapp privacy, whatsapp security,
whatsapp hack, whatsapp account hack, whatsapp otp scam, whatsapp 6 digit code, two step verification whatsapp, cyber safety hindi,
encryption kya hai, tech facts hindi, how it works hindi, 3d animation, unfiltered avir

Pinned comment: Tumhara Two-step verification ON hai? HAAN ya NAHI 👇 (Nahi hai toh abhi Settings > Account mein on karo 🔐)
Settings: Altered or synthetic content → Yes · Audience: not made for kids · Category: Science & Technology · Language: Hindi ·
Comments on · Remixing allowed · Post 6–9 pm IST.
Thumbnail: thumb_master.png (`host3d/wa_master_thumb.py`): "WHATSAPP BHI · NAHI padh sakta 🤯", shocked Avir with a stop hand,
red 6-digit code inset, phone "SERVER ko dikhta: 🔒 #@!%&*?", "😱 Phir account chori kaise?".

## Instagram Reel caption
WhatsApp bhi tumhara message NAHI padh sakta 🤯🔐

Server ko sirf dikhta hai: #@!%&*? 😂
Par phir bhi accounts chori hote hain… kyun? 😱

⚠️ 6-digit code KISI ko mat do (dost ko bhi nahi)
✅ Two-step verification ON karo

📤 Us dost ko bhejo jo sochta hai "WhatsApp sab padhta hai"
💬 2-step ON hai? HAAN / NAHI

🎬 3D animation · 🤖 AI creator · Source: WhatsApp Help Center
#WhatsApp #TechFacts #CyberSafety #TechInHindi #DigitalSafety

Alt text: 3D animation of a WhatsApp-style chat message locked in a steel box that a server cannot read, then Avir, an AI creator,
explains public and private keys and warns never to share the 6-digit WhatsApp code.

## Before posting / monetising
- Voice was made on the ElevenLabs **free tier**: no commercial licence and attribution required. Upgrade or re-voice before monetising.
- ElevenLabs credits left this month: about 2,170 of 10,000.
- "WhatsApp" is named factually; the 3D chat UI is generic (no WhatsApp logo).

## Render notes (20 Dec 2026)
- Final: 1080x1920, 48.7 s, −14.5 LUFS, true peak −4.1 dBTP. viral_check 25/26 (WARN: length 48.7 s).
- 3D: `host3d/wa3d.py` (hook + flow; bevelled glossy phones, area/rim lights, depth of field), Cycles CPU, 5 samples + fast OIDN.
- New Avir spots: `host3d/day_plates.py` anchors `lib` (library armchair) and `cab` (cabana sofa); plates bg/fg_lib_close, bg/fg_cab_close.
  (`fam` family-lounge plate was rendered but not used: plain wall.) Avir: `WaAvir` via `render_stills_par.sh`.
  Edit: `host3d/wa_edit.py`. Thumbnail: `host3d/wa_master_thumb.py`.
- Video files are not committed (repo rule); they live in the session scratchpad.

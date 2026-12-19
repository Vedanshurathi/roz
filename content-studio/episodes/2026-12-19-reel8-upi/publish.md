# Reel 8: "UPI se paise seconds mein kaise?" (approval package, NOT published)

About 48 s, 1080x1920, Hinglish. Voice: ElevenLabs "Mayank" (eleven_v4), one take (624 credits; word timings came with the
speech, so no transcription was needed).
Structure: 3D hook (₹10 chai paid by QR; the coin loops through 4 places; a night city full of payments, counter to ~9,500 per
second) → Avir asks the question → split screen: 3D flow on top (app → NPCI → your bank with PIN → shopkeeper's bank), Avir below
(living room, swing area, bedroom; the room changes are not mentioned) → PIN safety card → send ask + comment ask.
**Turn on YouTube's "Altered or synthetic content" and Instagram's "AI info" label.** The hook is labelled "3D animation" on screen.

## Facts used and sources (checked 19 Dec 2026)
1. **How a UPI payment moves (simplified):** the payer's UPI app sends the request to NPCI's UPI switch; NPCI resolves the payee's
   UPI ID (VPA) and routes the debit request to the payer's bank and the credit request to the payee's bank; the status comes back
   along the same chain. NPCI approves the issuer banks, PSP banks and third-party apps that take part.
   - https://npci.org.in/what-we-do/upi/roles-responsibilities (NPCI; seen in search results)
   - https://docs.oracle.com/cd/G33184_01/RHTML/India_UPI/Responsive%20HTML5/UPI/UPI/UPI.htm (technical reference)
   - Agreeing explainers: Razorpay, PhonePe Business, M2P Fintech.
2. **UPI PIN only for sending money:** "Enter UPI PIN ONLY to deduct money from your account. UPI PIN is NOT required for
   receiving money."
   - https://npci.org.in/what-we-do/upi/upi-safety-shield (NPCI UPI Safety Shield)
3. **~9,500 payments per second:** NPCI data for November 2026: 24.72 billion UPI transactions, a record ~824 million a day
   (824 million ÷ 86,400 s ≈ 9,500 per second).
   - https://www.businesstoday.in/latest/trends/photo/upi-in-november-about-9500-payments-every-second-and-a-record-824-million-a-day-570538-2026-12-01
   - https://inc42.com/buzz/upi-transactions-fall-2-9-mom-to-24-72-bn-in-november/
Note: npci.org.in cannot be opened from the build machine (network blocked); the NPCI wording above comes from search results.
Please open the NPCI Safety Shield link once before posting. The reel says "kuch hi seconds" (no exact timing claim).

## YouTube Shorts (no #shorts)
Title: ₹10 Ki Chai = 4 Jagah Ka Safar 🤯 UPI Ka Asli Raaz!

Description:
₹10 ki chai. QR scan. Kuch seconds.
Aur paisa 4 jagah ghoom ke aaya 🤯

📱 App → 🔀 NPCI → 🏦 Tumhara bank → 🏪 Dukaandaar
⚠️ UPI PIN sirf BHEJNE ke liye. Lene ke liye KABHI nahi!

📤 Us dost ko bhejo jo ₹10 bhi UPI se deta hai

🎬 3D animation · 🤖 Avir is an AI-generated creator · 🎙️ Voice: ElevenLabs
Source: NPCI (UPI roles, Safety Shield, Nov 2026 data)

#UPI #TechFacts #HowItWorks

Tags: upi, how upi works, upi kaise kaam karta hai, npci, upi payment, upi pin, upi fraud, upi safety, upi scam, digital payment
india, phonepe google pay, tech facts hindi, how it works hindi, unfiltered avir

Pinned comment: Tumhara last UPI payment kitne ka tha? 👇 Sabse chhota jeetega 😂
Settings: Altered or synthetic content → Yes · Audience: not made for kids · Category: Science & Technology · Language: Hindi ·
Comments on · Remixing allowed · Post 6–9 pm IST.
Thumbnail: thumb_master.png (`host3d/upi_master_thumb.py`): "₹10 = 4 JAGAH · kuch SECONDS mein 🤯", shocked Avir with a stop hand,
chai-stall QR inset, phone "₹10 PAID" with the 4 stops, "⚠️ PIN kab NAHI daalna?".

## Instagram Reel caption
₹10 ki chai… aur paisa 4 jagah ghoom aaya 🤯☕

📱 App → 🔀 NPCI → 🏦 Tumhara bank → 🏪 Dukaandaar
India mein har second ~9,500 UPI payments ⚡

⚠️ PIN sirf BHEJNE ke liye. Lene ke liye KABHI nahi!

Last UPI kitne ka tha? Comment karo 👇
📤 Us dost ko bhejo jo ₹10 bhi UPI se deta hai 😂

🎬 3D animation · 🤖 AI creator · Source: NPCI
#UPI #TechFacts #HowItWorks #TechInHindi #DigitalIndia

Alt text: 3D animation of a ₹10 chai payment by QR code: a glowing coin travels from the phone through NPCI and two banks; then
Avir, an AI creator, explains each step and warns that the UPI PIN is only needed to send money, never to receive it.

## Before posting / monetising
- Voice was made on the ElevenLabs **free tier**: no commercial licence and attribution required. Upgrade or re-voice before monetising.
- ElevenLabs credits left this month: about 2,880 of 10,000.

## Render notes (19 Dec 2026)
- Final: 1080x1920, 47.5 s, −14.7 LUFS, true peak −4.2 dBTP. viral_check 24/26 (WARN: length 47.5 s; one 3.2 s stretch at 44 s).
- 3D: `host3d/upi3d.py` (hook + flow), Cycles CPU, 4 samples + fast OIDN. Avir: `UpiAvir` via `render_stills_par.sh`.
  Edit: `host3d/upi_edit.py`. Thumbnail: `host3d/upi_master_thumb.py`.
- Video files are not committed (repo rule); they live in the session scratchpad.

#!/usr/bin/env python3
"""Avir World v12: real voices for the game's conversations. Every line people say (and Avir's replies) is spoken offline with
Kokoro (sherpa-onnx): women hf_alpha / hf_beta, men hm_omega, Avir hm_psi (his video voice). Writes small mono MP3s and an index
keyed by the on-screen text (letters and digits only, lower case), which the game uses to play the matching clip.
  python3 game_voices.py <out_dir>        (KOKORO_DIR or ~/.cache/video-tools/kokoro-multi-lang-v1_0)"""
import json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np, sherpa_onnx

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
KEY = lambda t: re.sub(r'[\W_]+', '', t, flags=re.UNICODE).lower()
# (screen text, spoken Devanagari, voices)   n = NPC (both a woman's and a man's take), a = Avir, or explicit voice ids
NPC = [('Bhai, AVIR FAST kitne baje aayegi?', 'भाई, अविर फ़ास्ट कितने बजे आएगी?'), ('Aaj local mein itni bheed hai… daily ka hai!', 'आज लोकल में इतनी भीड़ है… डेली का है!'),
  ('Chai pi lo, station wali chai best hai ☕', 'चाय पी लो, स्टेशन वाली चाय बेस्ट है!'), ('Metro A1 Cyber City jaati hai na?', 'मेट्रो ए वन साइबर सिटी जाती है ना?'),
  ('AC metro mein garmi se bach gaye 😅', 'एसी मेट्रो में गर्मी से बच गए!'), ('Arre Avir! Aaj naya video kab aa raha hai?', 'अरे अविर! आज नया वीडियो कब आ रहा है?'),
  ('Society ka gate ab automatic hai, mast hai na?', 'सोसाइटी का गेट अब ऑटोमैटिक है, मस्त है ना?'), ('RozBazaar se sabzi mangwayi? 10 minute mein aa jaati hai!', 'रोज़बाज़ार से सब्ज़ी मँगवाई? दस मिनट में आ जाती है!'),
  ('Bhai yahan RozBazaar ka office hai, interview dene aaya hoon 🤞', 'भाई यहाँ रोज़बाज़ार का ऑफ़िस है, इंटरव्यू देने आया हूँ।'), ('Lunch break hai, market chalein? Vada pav mast hai', 'लंच ब्रेक है, मार्केट चलें? वड़ा पाव मस्त है!'),
  ('Unfiltered Studios dekha? Avir ka studio hai!', 'अनफ़िल्टर्ड स्टूडियोज़ देखा? अविर का स्टूडियो है!'), ('Arre Avir beta! Chai piyoge? ☕', 'अरे अविर बेटा! चाय पियोगे?'),
  ('Beta, khana kha ke jaana! 🍛', 'बेटा, खाना खा के जाना!'), ('Tumhara naya video dekha, bahut badhiya! 📱', 'तुम्हारा नया वीडियो देखा, बहुत बढ़िया!'),
  ('Cricket dekh rahe ho? India jeet raha hai! 🏏', 'क्रिकेट देख रहे हो? इंडिया जीत रहा है!'), ('Avir! Meeting 5 minute mein hai 😬', 'अविर! मीटिंग पाँच मिनट में है!'),
  ('Coffee machine phir se kharab hai ☕', 'कॉफ़ी मशीन फिर से ख़राब है।'), ('Boss ne kaha aaj deadline hai 😅', 'बॉस ने कहा आज डेडलाइन है।'),
  ('Tumhara reel office mein viral hai! 🔥', 'तुम्हारा रील ऑफ़िस में वायरल है!'), ('Namaste! Kaise ho?', 'नमस्ते! कैसे हो?'), ('Aaj mausam accha hai na?', 'आज मौसम अच्छा है ना?'),
  ('Chalo, milte hain! 👋', 'चलो, मिलते हैं!'), ('😄 Haha, sahi hai!', 'हाहा, सही है!'), ('Accha accha, theek hai!', 'अच्छा अच्छा, ठीक है!'), ('Wah! Milte hain phir.', 'वाह! मिलते हैं फिर।'),
  ('🙏 Dhanyavaad bhai!', 'धन्यवाद भाई!')]
AVIR = [('Board pe dekho, 2 minute mein!', 'बोर्ड पे देखो, दो मिनट में!'), ('Pata nahi yaar', 'पता नहीं यार।'), ('Haan, office time hai', 'हाँ, ऑफ़िस टाइम है।'),
  ('Main toh auto se jaunga', 'मैं तो ऑटो से जाऊँगा।'), ('Sahi baat!', 'सही बात!'), ('Abhi nahi', 'अभी नहीं।'), ('Haan, agla stop!', 'हाँ, अगला स्टॉप!'), ('Board check karo', 'बोर्ड चेक करो।'),
  ('Bilkul!', 'बिल्कुल!'), ('Haan yaar', 'हाँ यार!'), ('Jaldi aayega, subscribe karo!', 'जल्दी आएगा, सब्सक्राइब करो!'), ('Shooting chal rahi hai', 'शूटिंग चल रही है।'),
  ('Haan, ekdum smart', 'हाँ, एकदम स्मार्ट!'), ('Kabhi kabhi atak jaata hai', 'कभी कभी अटक जाता है।'), ('Haan, phone se order kiya', 'हाँ, फ़ोन से ऑर्डर किया।'), ('Abhi karta hoon', 'अभी करता हूँ।'),
  ('All the best!', 'ऑल द बेस्ट!'), ('Tension mat lo', 'टेंशन मत लो!'), ('Chalo!', 'चलो!'), ('Baad mein', 'बाद में।'), ('Main hi Avir hoon 😎', 'मैं ही अविर हूँ!'), ('Haan, ekdum cool', 'हाँ, एकदम कूल!'),
  ('Haan aunty, zaroor!', 'हाँ आंटी, ज़रूर!'), ('Abhi nahi, shukriya', 'अभी नहीं, शुक्रिया।'), ('Pakka aunty!', 'पक्का आंटी!'), ('Pet bhara hai', 'पेट भरा है।'),
  ('Thank you uncle! 🙏', 'थैंक यू अंकल!'), ('Subscribe kiya?', 'सब्सक्राइब किया?'), ('Haan! Score kya hai?', 'हाँ! स्कोर क्या है?'), ('Main baad mein dekhunga', 'मैं बाद में देखूँगा।'),
  ('Aa raha hoon!', 'आ रहा हूँ!'), ('Slides ready hain', 'स्लाइड्स रेडी हैं।'), ('Chai pe chalo phir', 'चाय पे चलो फिर!'), ('Main theek karta hoon', 'मैं ठीक करता हूँ।'), ('Ho jayega!', 'हो जाएगा!'),
  ('Kal tak?', 'कल तक?'), ('Haha, thank you!', 'हाहा, थैंक यू!'), ('Share karo aur', 'शेयर करो और!'), ('Badhiya! Aap?', 'बढ़िया! आप?'), ('Sab mast', 'सब मस्त!'),
  ('Haan, ghoomne ka din hai', 'हाँ, घूमने का दिन है!'), ('Baarish aa sakti hai', 'बारिश आ सकती है।'), ('Bye 👋', 'बाय!')]
FIXED = [('greet_aunty', 'अरे बेटा, आओ आओ!', 'hf_beta'), ('greet_uncle', 'अविर! बैठो बैठो।', 'hm_omega'), ('greet_cousin', 'भैया! सेल्फ़ी?', 'hf_alpha'),
  ('greet_boss', 'आह अविर, परफ़ेक्ट टाइमिंग!', 'hm_omega'), ('greet_staff', 'हाय अविर!', 'hf_alpha'), ('greet_reception', 'वेलकम!', 'hf_alpha'),
  ('rider_here', 'आ गया भैया!', 'hm_omega'), ('rider_call', 'भैया, मैं आ गया! आपका ऑर्डर ले आया हूँ, बाहर आ जाइए।', 'hm_omega'), ('auto_where', 'कहाँ चलना है, साहब?', 'hm_omega')]

d = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache/video-tools/kokoro-multi-lang-v1_0'))
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
    model=str(d / 'model.onnx'), voices=str(d / 'voices.bin'), tokens=str(d / 'tokens.txt'), data_dir=str(d / 'espeak-ng-data'), dict_dir=str(d / 'dict'),
    lexicon=','.join(str(d / f) for f in ('lexicon-us-en.txt', 'lexicon-zh.txt')), lang='hi'), num_threads=4), max_num_sentences=1)
tts = sherpa_onnx.OfflineTts(cfg)
NAMES = 'af_alloy,af_aoede,af_bella,af_heart,af_jessica,af_kore,af_nicole,af_nova,af_river,af_sarah,af_sky,am_adam,am_echo,am_eric,am_fenrir,am_liam,am_michael,am_onyx,am_puck,am_santa,bf_alice,bf_emma,bf_isabella,bf_lily,bm_daniel,bm_fable,bm_george,bm_lewis,ef_dora,em_alex,ff_siwis,hf_alpha,hf_beta,hm_omega,hm_psi,if_sara,im_nicola'.split(',')
index = {}
def say(key, text, voice, tag, speed=1.06):
    a = tts.generate(text, sid=NAMES.index(voice), speed=speed); x = np.clip(np.array(a.samples), -1, 1)
    wav = OUT / f'_{key}_{tag}.wav'; mp3 = f'{key}_{tag}.mp3'
    with wave.open(str(wav), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5',
                    '-ar', '24000', '-ac', '1', '-b:a', '48k', str(OUT / mp3)], check=True); wav.unlink()
    index.setdefault(key, {})[tag] = mp3
for t, dv in NPC: k = KEY(t); say(k, dv, 'hf_alpha' if len(k) % 2 else 'hf_beta', 'f'); say(k, dv, 'hm_omega', 'm')
for t, dv in AVIR: say(KEY(t), dv, 'hm_psi', 'a')
for k, dv, v in FIXED: say(k, dv, v, 'x')
json.dump(index, open(OUT / 'index.json', 'w'), ensure_ascii=False)
print('voices', sum(len(v) for v in index.values()), 'clips,', round(sum(f.stat().st_size for f in OUT.glob('*.mp3')) / 1e6, 2), 'MB')

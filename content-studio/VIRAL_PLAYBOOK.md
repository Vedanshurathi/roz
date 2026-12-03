# Viral playbook: AI creators, AI avatars, education/tech shorts (research, 3 Dec 2026)

What we learned from researching AI creators/avatars, AI-made documentaries and education/tech short-form, and what we
**changed in our own pipeline** because of it. Numbers from marketing blogs are marked as unverified; platform statements
are preferred. Sources at the bottom.

## 1. What the platforms actually reward (primary signals)
- **Instagram (Adam Mosseri, 2025 and repeated in 2026):** the top signals are **watch time**, **likes per reach** and **sends per
  reach**. Sends (DM shares) matter most for reaching **non-followers**. **Originality** is a ranking principle:
  reposted or recycled content is pushed down. The "sends are 3–5x likes" figure is folklore; Mosseri only says "slightly more".
- **Instagram Trial Reels** (official, Dec 2024, expanded 2025): a reel can be shown **only to non-followers first**. If it does
  well, it can be shared to followers. Use it to A/B-test hooks without hurting the main grid.
- **YouTube Shorts:** the official retention metric is **"viewed vs swiped away"**. Monetisation counts **engaged views**.
  YouTube publishes **no** threshold; "70% viewed" style numbers are creator folklore.
- **YouTube monetisation, inauthentic content** (renamed July 2025, clarified July 2026): **mass-produced / repetitive / templated AI
  videos, emotionally manipulative content, and AI personas posing as human experts on sensitive topics are NOT
  monetisable**, and whole channels can be removed from the Partner Program (YPP). AI as a *tool* (script, edit, voice) is fine
  **if every video adds unique value**. A Bible-story AI channel with about 588K subscribers was reportedly demonetised for this.
- **Labels:** YouTube requires "altered or synthetic content" disclosure for realistic AI, and Meta labels AI video. In
  experiments, an AI label lowers *perceived authenticity* but doesn't consistently lower trust or sharing. **Quality and
  context matter more than the label.** The backlash is against *low-quality* AI ("slop"), not AI itself.

## 2. What famous AI creators / avatars teach us
- **Lil Miquela** (~2M+ IG), **Imma**, **Aitana López** (~400K), **Lu do Magalu** (~10M, a brand mascot): they win through a **consistent
  character** with a **specific niche** and a life story. Brand deals follow niche fit, not raw follower count. A real team runs them (Aitana: a
  team of 11).
- **India: Kyra** (FUTR Studios, ~240–260K IG, boAt/L'Oréal/Titan/Realme deals) and **Naina** (Avtr Meta Labs, ~320–350K, Puma/Pepsi/Nykaa):
  Indian audiences accept AI personas when the persona has a **clear identity and lifestyle**, and posts are labelled.
- **Evidence is mixed:** one peer-reviewed study of about 99.7K posts found that **human influencers get more engagement than virtual ones**.
  So an AI character must earn attention through **usefulness, story and craft**, not novelty.
- **Avir's edge:** a consistent face, a real home and studio, a real voice persona, **real demos** and honest disclosure.

## 3. What viral education / AI-made content does
- **Zack D. Films** (huge 3D shorts): a **shocking visual premise in second 0**, a **single curiosity question** ("what happens if…"),
  a body/science topic, a **consistent recognisable 3D look**, very little talk, and SFX-driven. The lesson: **the visual premise IS the hook.**
- **Faceless AI documentary channels:** science and history win (Education & Science RPM is highest in one 300-channel dataset).
  Generic AI history is saturated and easily rejected. **Niche angles** (tech history, inventors) still work. Kurzgesagt is the
  quality ceiling: a consistent art style and real research.
- **Question → partial answers → final answer** (the format the owner liked): open a **curiosity gap** in the first 2 s, give
  **small partial reveals** (micro-hooks every ~10–15 s) and **close the loop at the very end**, ideally so the last line flows back
  into the first (rewatch). In education, the complete lesson inside the clip turns the loop into a second view.
- **India:** Hinglish lowers friction (open in Hindi, punch an English keyword). Teachers' one-concept demos, and long research
  explainers (Dhruv Rathee style) work.

## 4. Rules we now follow (and the checker enforces)
1. **Frame 1 = hook:** a face/visual premise **plus** bold on-screen text **plus** the first spoken word by **0.4 s**. No intro, no logo.
2. **Visual change every ≤ 3 s** (cut, zoom, card, text, gesture). The checker flags any longer static stretch.
3. **One curiosity gap**, answered at the end; a **micro-reveal every 8–15 s** (rule 1, 2, 3 / clue 1, 2, 3).
4. **Length:** 20–45 s by default (max 60 s). Cut anything that isn't the answer's path.
5. **End in a loop:** no fade-to-black. The last frame/line leads back into the first. Pair it with **one** CTA.
6. **Ask for sends, not just likes:** "ye reel us dost ko bhejo jo…", on screen *and* in the caption (sends = non-follower reach).
7. **Originality:** every video has a **new real demo / real fact / real experiment**. Never re-skin the same script. Keep human
   decisions documented (script approval, edits) in `episodes/*/publish.md`.
8. **Honesty:** AI label on screen + platform AI toggles; no fake numbers ("99%", "10x") unless sourced.
9. **Test hooks with Trial Reels:** make 2 hook variants (A/B) for important reels, post B as a Trial Reel, keep the winner.
10. **Series identity:** the same Avir look, colour system (dark + orange), numbered series titles, so viewers recognise the channel instantly.
11. **Loudness** −14 LUFS, true peak ≤ −1 dB; captions on (most people watch muted); nothing important under the platform UI.

## 5. What we changed in the pipeline (real)
- `host3d/viral_check.py`: automated scorecard on every final video (hook timing, frame-1 text, static stretches, length,
  loudness, fade-to-black, captions, CTA, send-CTA, AI label). Run it before every approval package.
- `.claude/skills/video-editor/SKILL.md`: the rules above added to "Rules of thumb".
- Reel 5 updated from the checker's findings (see its publish.md).

## 6. Round 2 findings (deeper research)
- **AI presenters fade if they're only novel.** An academic study of OTV's AI anchor **Lisa** (India's first regional AI news anchor)
  found that views were high at first because people were curious, then **declined as the novelty wore off**. A randomized study of explainer
  videos found an AI avatar was seen as novel but **less engaging than a human**: "novelty alone cannot compensate". Uncanny
  eeriness lowers credibility. **Lesson for Avir:** never sell "an AI is talking". Sell the **content** (a real demo, a useful answer, a story),
  keep realism high and gestures natural, and give him a personality and running stories.
- **Length (Instagram):** brand data for 2026 (Socialinsider) shows the best engagement and median views at **45–60 s**. Buffer finds reach holds up to about 90 s
  and drops sharply past 3 min. Many clips under 30 s get high completion. **Our default: 30–45 s for tips, up to 60 s for stories.**
- **Frequency (Buffer, 2.1M IG posts):** **3–5 posts per week** roughly doubles follower growth vs 1–2. **Consistency** (posting most weeks) beats bursts.
  On TikTok, more posts = more chances of a breakout (the median post stays low). **Plan: 3 Avir reels/week minimum.**
- **Instagram SEO:** public posts and reels from professional accounts can appear in **Google search**. Captions, alt text and keywords
  matter. Keep the keyword line ("AI kaise use kare…") and write alt text every time.
- **Hooks with data (OpusClip, self-reported, about 13.5M clips):** the best-performing openers are **showcase/result-first** (TikTok) and
  **credibility/authority** (YouTube). Slow "story setup" openers are the weakest. → Open with the **result or the proof** ("same AI, see
  this answer"), not with background.
- **MrBeast production guide (leaked 2024):** the **first minute decides everything**, and the opening must **prove the thumbnail/title
  promise immediately**. Every later section has a job. For shorts that means **second 1 must deliver what the cover promised**.
- **Veritasium ("Clickbait is unreasonably effective"):** packaging (title + thumbnail) decides success. Use **"legitbait"**, a
  curiosity title that is **accurate**, never a "clicktrap" that breaks the promise. Test titles and thumbnails.
- **Kurzgesagt:** deep research, an expert-checked **source sheet** for every video, a **consistent art style**. Trust is the long-term moat.
  → Keep a sources list in every `publish.md`.

## 7. What Avir must change (action list, not yet applied to new videos)
1. **Result-first hooks:** show the payoff/proof in frame 1 (e.g. the perfect answer, the finished poster), then rewind into "how".
2. **The cover = frame 1 = the promise.** The first second must visibly deliver it.
3. **A series, not one-offs:** a numbered format people can binge (e.g. "AI Galti #1, #2…", "Real ya AI? #1…"), with the same look and slot.
4. **3–5 posts/week, at fixed days** (consistency > bursts). Batch-produce scripts weekly.
5. **Personality and continuity:** a running story about Avir's life, home and studio and his experiments, so the character isn't just novelty.
6. **Sends as the main CTA** + one comment keyword. Every caption: keyword line + alt text + 3–5 hashtags.
7. **Run `viral_check.py`** on every final video and fix WARN/FAIL before approval. Test 2 hooks with Trial Reels.
8. **A sources sheet** in every publish.md; no unsourced numbers.

### Round 2 sources
[Lisa viewership study (ResearchGate)](https://www.researchgate.net/publication/389575578_DECODING_THE_SUCCESS_OF_INDIA'S_FIRST_AI_NEWS_ANCHOR_LISA_A_STUDY_OF_VIEWERSHIP_AND_AUDIENCE_ENGAGEMENT_ON_OTV'S_ENGLISH_YOUTUBE_CHANNEL) ·
[SCMP on India's AI newsreaders](https://www.scmp.com/week-asia/lifestyle-culture/article/3228570/indias-ai-newsreaders-are-multilingual-cost-saving-and-never-tired-can-they-replace-humans) ·
[AI avatar vs human explainer RCT (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13320012/) ·
[Uncanny valley & AI presenters (MDPI)](https://www.mdpi.com/0718-1876/21/5/141) ·
[Reels length benchmarks (ByteCap)](https://www.bytecap.io/research/best-instagram-reels-length) ·
[Reels length (FeedHive)](https://www.feedhive.com/blog/instagram-reels-length) ·
[Buffer creator growth playbook](https://buffer.com/resources/creator-growth-playbook/) ·
[Instagram posts on Google (Buffer)](https://buffer.com/library/instagram-search/) ·
[Instagram indexing (Metricool)](https://metricool.com/instagram-indexing-on-google/) ·
[OpusClip viral video data](https://www.opus.pro/research/how-to-make-viral-video) ·
[OpusClip YouTube hooks](https://www.opus.pro/research/best-video-hooks-youtube) ·
[MrBeast guide (Tubefilter)](https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/) ·
[MrBeast memo (Simon Willison)](https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/) ·
[Veritasium: We Need To Talk About Clickbait](https://www.veritasium.com/videos/2021/8/17/we-need-to-talk-about-clickbait) ·
[Kurzgesagt: our video process](https://kurzgesagt.org/youtube/)

## Sources (round 1)
- Instagram signals: [Buffer](https://buffer.com/resources/instagram-algorithms/), [Kompozy on Mosseri](https://kompozy.io/news/instagram-mosseri-ranking-signals-guidance), [CreatorLane: Mosseri vs measured](https://creatorlanehq.com/blog/instagram-algorithm-2026-mosseri-vs-measured)
- Trial Reels: [Meta announcement](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first/), [Instagram Creators blog](https://creators.instagram.com/blog/instagram-trial-reels), [TechCrunch](https://techcrunch.com/2024/12/10/instagram-rolls-out-trial-reels-that-arent-shown-to-a-creators-followers)
- YouTube Shorts metrics: [Metricool](https://metricool.com/youtube-shorts-algorithm/), [1of10](https://1of10.com/blog/youtube-shorts-analytics/)
- YouTube inauthentic content: [TechCrunch, Jul 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/), [TechRepublic](https://www.techrepublic.com/article/news-youtube-ai-video-monetization-rules/), [Fliki on demonetisation](https://fliki.ai/blog/youtube-ai-demonetization)
- AI labels & trust: [Frontiers in Psychology 2026](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2026.1975796/full), [MDPI Behavioral Sciences](https://www.mdpi.com/2076-328x/16/6/957), [TikTok disclosure study (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13405702/), [Kapwing stats](https://www.kapwing.com/resources/55-ai-generated-video-statistics-disclosure-detection-and-trust/)
- AI influencers: [Aitana López (Wikipedia)](https://en.wikipedia.org/wiki/Aitana_L%C3%B3pez), [Hypefy 2026 list](https://hypefy.ai/blog/top-ai-influencers-on-instagram), [Kyra (Wikipedia)](https://en.wikipedia.org/wiki/Kyra_(virtual_influencer)), [SheThePeople: Naina & Kyra](https://www.shethepeople.tv/lifestyle/indian-ai-generated-influencers-naina-kyra-4739622), [PaySpace: India's AI influencers](https://payspacemagazine.com/articles/who-are-indias-ai-influencers-and-what-do-they-mean-for-creator-marketing/)
- Zack D. Films: [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebAnimation/ZackDFilms), [ivideonow analysis](https://ivideonow.com/blog/why-zack-d-films-dominates-youtube-shorts-with-unsettling-3d-animation-content-en)
- Faceless AI documentaries: [OverseerOS](https://www.overseeros.com/blog/faceless-ai-history-channels), [GenMediaLab](https://www.genmedialab.com/tutorials/faceless-youtube-channel-ai/), [faceless.my](https://faceless.my/youtube/top-faceless-youtube-channels/)
- Curiosity loops: [ACM "Curious Shorts"](https://dl.acm.org/doi/10.1145/3706598.3713951), [OpusClip hooks](https://www.opus.pro/blog/youtube-shorts-hook-formulas), [education arcs](https://www.influencers-time.com/crafting-narrative-arcs-for-short-burst-educational-videos/)
- India education creators: [Confluencr](https://confluencr.com/top-indian-education-influencers-on-youtube/), [TrueFan Hinglish hooks](https://www.truefan.ai/blogs/youtube-shorts-attention-grabbing-hooks-tips)

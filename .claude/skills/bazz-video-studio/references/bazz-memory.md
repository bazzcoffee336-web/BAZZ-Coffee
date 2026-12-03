# BAZZ memory (what Claude learned working with the owner, saved 2 Dec 2026)

**Read references/ig-marketing-lessons.md before planning any Instagram Reel (owner rule, 3 Dec 2026).**

## The owner
- Writes simple English. Wants premium, free, fast work, and a link after every change.
- "First time ask, then do it": approved kinds are in bazz-ebooks branch `growth`, growth/approvals.md
  (daily-reel approved 2 Dec 2026). Always ask for complaints, refunds, payment, legal, health, upset people.
- Works in ONE session only (owner's wish, 2 Dec 2026): do the work in the main session, don't start new sessions.
- Never ask for API keys or passwords in chat. No fake reviews, no owner name in public, no named sources in posts.
- Never mention download-link time limits, never say "launching soon", no "Voice: ElevenLabs" credit line.
- Power words: invest (not buy), challenge (not problem), client (not customer), value (not cost), experience (not try).
- Price: every book $89.99 (136,335 IQD), paid via Wayl. Store bazzbooks.store; pages product, money, calm,
  career, fitness, hair, face.

## What the owner liked / rejected (videos)
- Liked: motion-graphics videos where the book's character does a different move per section (1 Dec);
  the Blender/MPFB 3D girl's movement (2 Dec), but the face must look premium (Pixar-cute, big eyes).
- Rejected as "so ugly": static prop overlays, a hand-modelled toy girl, a free AI 3D image, 2D cut-out puppets
  (holes behind moved arms), doll/plastic faces.
- Voice only, no music. Voice: "Joe - Cool Presenter" (ElevenLabs ExKxkRpZWnl4ImIPkTZL, eleven_v4, 1 take).

## PDF chapter videos (owner's rules, 2 Dec 2026)
- NO character in the chapter videos of every book EXCEPT The 20-Minute Home Workout (fitness keeps its character).
  The character appears only on the PDF pages. Instead: kinetic letters (word by word, gold key words), animated
  gold emblems/symbols (step numbers, moon, check, etc.) and moving objects. Engine: SPEC.nochar=true, anim "focus".
- Chapter 1 videos must NOT say "The full book is at bazzbooks.store" (cut that line; no store line on screen).
- Builder: scratchpad mg/autospec.py makes a spec from whisper word timings (tmp-mg-face branch tmp/mg/).

## Daily premium Reel pipeline (proven 2 Dec 2026)
1. Growth memory (branch growth): lessons -> results (x normal = views / median of last 10) -> hooks -> pick hook.
   Winners so far: bold statement hooks (12.6x) and timely rules (13.7x); vague questions and news flop.
2. Tip only from the book's full.md; fact check every line.
3. Voice first (ElevenLabs returns word timings) -> section start times.
4. Motion graphics: scratchpad mg/engine.html + a spec (example mg/r1202.js), the book's char.png,
   `node sheet.js spec out.png` (look + blind-critic score) -> `node renderv.js spec out_silent.mp4`.
5. Transfer: the local container cannot reach Higgsfield/ElevenLabs/CloudFront. Push the silent mp4 to bazz-coffee
   branch tmp-mg-face (tmp/), then in the Higgsfield sandbox curl raw.githubusercontent + the ElevenLabs content_url,
   mux (loudnorm I=-14 TP=-1.5), PUT to the media_upload URL, media_confirm -> cloudfront URL.
6. Images for Instagram/Pinterest: host at bazzbooks.store/assets/ig/reels/<name>/ via a squash-merged PR.
7. Publish: INSTAGRAM_POST_IG_USER_MEDIA (REELS, share_to_feed, audio_name "BAZZ Voice") then
   INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH (max_wait 240); PINTEREST_CREATE_PIN on board 278097414429605573.

## Scheduled tasks
- Daily Reel trig_01FiQVSNHAnkVyDQwfLDg3cv (18:47 Baghdad), comments trig_01HkbtZ3obDvxoiMZmpLzdFB,
  weekly lessons trig_01AvD7ncaG1o8vxjABGzyN7n (Fri 11:23 Baghdad).

- YouTube channel "Texy" (@texy-b3w) is SEPARATE from BAZZ (owner, 3 Dec 2026): never add BAZZ, the books, the store or any BAZZ promo to Texy videos, titles or descriptions. Texy = interesting stories, facts and funny explainers. Always ask the owner before posting anything on YouTube or Instagram.

- BOOK VIDEOS HAVE NO CHARACTER (owner, 3 Dec 2026): every BAZZ book (PDF) Reel/video/pin is made without a character, using animated objects, icons, numbers, the book cover and pages, and kinetic text. ONLY the "20-Minute Home Workout" (fitness) book keeps its character. Still premium every time.

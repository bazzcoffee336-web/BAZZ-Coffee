# Viral Shorts style library (studied 3 Dec 2026)

Source: Tubefilter Top 50 (week of 22 Nov 2026): 42 of 50 are mainly Shorts.
Plus a yt-dlp scan of 50 channels (median views of their last 200–400 Shorts) and one top
Short per style downloaded and measured (length, scene cuts, words/s, opener).
When the owner names a style, use its recipe. Every recipe is free (Blender/MPFB, three.js, ffmpeg, whisper).
Never copy a channel's characters, sets, names or music. Make our own version.

## Numbers (median views of recent Shorts)
| Channel | Median | Style |
|---|---|---|
| MrBeast | 339M | giveaway / big stunt, real |
| Stokes Twins | 60M | weird-person / prank story, real |
| Mark Rober | 53M | science gadget, real |
| NileRed | 15M | one chemical, one shot, explained |
| Topper Guild, How Ridiculous | 12–14M | "How many / X vs Y" test |
| Daniel LaBelle | 14M | silent physical comedy ("If X was a sport") |
| Zack D Films | 9.6M | 3D body/process explainer |
| ZHC Crafts | 10M | rating / challenge art |
| Bayashi TV | 9.8M | silent food ASMR transformation |
| Kallmekris | 8.4M | one-actor character skits |
| Custerk Blox, Xenost | 4–7M | Roblox-style 3D "In this world…" story |
| Sierra & Rhia, Twin Twin, Diary of 4 | 2–5M | family kids lesson skits |
| SEEDPIT | 1.9M | 2D cartoon blob characters, no voice |
| DarDar SuperHero | 1.6M | kids body-learning ("How my tummy works") |
| Kurzgesagt | 2.6M | 2D flat explainer "X appears before you. Now what?" |

## Measured top Shorts
- Talking styles: 2.5–4.3 words/s; voice at 0.0 s. Reals cut every 1–1.5 s (MrBeast 36 cuts/40 s,
  Stokes 44/57 s, Xenost 56/61 s). Explainers with one subject cut rarely (NileRed 4/48 s,
  Kurzgesagt 7/56 s, Zack D 0–4).
- No-voice styles (Daniel LaBelle, Bayashi, KIMPRO, SEEDPIT) are global: no language barrier,
  music + sound effects only, the action itself is the hook.
- Length: 37–60 s for the biggest; story worlds run longer (Custerk 162 s).

## Recipes

### 1. "In this world…" 3D story (Xenost / Custerk Blox)
- Opener: "In this world, [rule]. So my [dad] is [funny result]." Then 6–10 beats of the rule's
  consequences, a twist, a happy end. First person, 4 words/s, a cut every ~1 s.
- Look: blocky toy-like characters, bright saturated park/town, big single-word captions
  centre-top (white, black outline, one word at a time).
- Make: three.js (kit from 3d-animator) or Blender low-poly; reuse one town set; cheap to render
  (EEVEE-like flat shading via Cycles 4 samples or three.js).

### 2. 3D body/process explainer (Zack D) → youtube-shorts.md formula + buildpro.py.

### 3. 2D flat "Now what?" explainer (Kurzgesagt)
- Opener: "A [thing] appears before you. Now what?" Science facts in scale steps. 3.4 words/s.
- Make: SVG/canvas in render.js (flat shapes, soft gradients, slow camera), few cuts.

### 4. Silent physical comedy (Daniel LaBelle) / food transformation (Bayashi)
- Needs real filming. We can only do it as 3D (MPFB human doing an exaggerated everyday task
  with sports-commentary framing). No voice: music + loud effects.

### 5. Cartoon blob story, no voice (SEEDPIT)
- Round 2D characters with faces in a night street, emoji bubbles, 3 cuts in 48 s, one
  continuous side-scroll. Make: canvas/SVG in render.js; music + effects; works in every language.

### 6. Kids learning (DarDar, Sierra & Rhia, Twin Twin)
- "Kids [safety rule]: [lesson]!" A small problem, a rule, a happy fix. Bright colours, kind voice,
  emoji in title. Make: 3D cartoon kids (Blender) or 2D; keep it safe and made-for-kids flagged.

### 7. "X vs Y" / "How many…" test (Topper Guild, Mrwhosetheboss, How Ridiculous)
- Title is the question. Escalating rounds ("$10… $30… $1000"), a winner every round, 2.5 words/s.
- Make: 3D simulation in Blender (rigid bodies) with score cards; real physics sells it.

### 8. One-subject science (NileRed)
- "This is [X]." Then what it does, one continuous macro shot, 2 words/s. Make: Blender macro
  with fluids/smoke shaders, slow push-in.

### Real-only (we cannot fake them well): giveaways (MrBeast), pranks (Stokes), skits with actors
(Kallmekris), real gadget/food. If asked, say so and offer the 3D version.

## Rules for every style
- 24 fps always (owner rule).
- Moving picture at frame 0, voice/action at 0.0 s, title = the question or the rule.
- Loopable end; no "subscribe".
- No-voice styles travel worldwide (good for the owner's non-English audience too).

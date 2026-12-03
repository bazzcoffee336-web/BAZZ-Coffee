# YouTube Shorts channel (owner's own channel, separate from BAZZ website/Instagram) — learned 3 Dec 2026

## Niche and format
- Niche: body facts, "What happens if…", English, ~20 s, one weird question per Short.
- Reference the owner gave: Zack D Films Shorts (X142JmrgOxQ, zmQ88EdHdQw, K3o3BdtXHVA, dQ2HrVoX7JQ). Their look:
  semi-realistic 3D humans (game-character realism, real proportions, plain clothes) in real-looking sets
  (kitchen, London street, space), small white bold captions in the lower-middle, 2–3 words at a time,
  calm narrator, a new shot every 1–3 s. Make our own version, never copy their characters or sets.
- Test 1 (clay "Tiny World" style, three.js) = good, but the owner wants REALISTIC characters like the reference.

## Free realistic pipeline (Higgsfield sandbox, Blender bpy 5.3 + MPFB 2.0.18)
- Install: uv venv -p 3.13, uv pip install bpy numpy (UV_CACHE_DIR + HOME=/home/user); MPFB zip from
  extensions.blender.org (sha256 c075b3e9…2dad); install with an ABSOLUTE path.
- build1m.py: male MPFB human, expression units as x_* shape keys (eye closure/slit, brows, mouth open, smile),
  scaled to the reference body height measured on the EVALUATED mesh (basis coords are not the final body).
- build2m.py = build2.py with male tweaks: short strand hair (NSEG 5, SEG .008), light lashes, tanner skin
  with pore bump + colour noise, crew-ish top with short sleeves, dark trousers.
- scenez.py: whole Short in one .blend: set, acting per shot keyed to the voice word times, keyed lights
  per shot (constant), one 50 mm lens, eased camera per shot with hard cuts. Arms down: aim upperarm with a
  world rotation_difference converted to local quaternion (euler guesses fail).
- Text objects facing -y: rotation (90°, 0, 0) — 180° on z mirrors them.
- Speed: sandbox standard = 1 CPU; XL = 4 CPU. Cycles 8 samples + adaptive + denoise + persistent data at
  540x960 ≈ 4.6 s/frame on XL → ~50 min for 21 s; render in chunks under the 15-min background limit,
  then upscale to 1080x1920 in ffmpeg. EEVEE does not run headless there.
- Captions: ASS file, Montserrat bold 64, white with yellow current word, MarginV 560, burned in ffmpeg.
- AI images cost ~818 ElevenLabs credits each (too much); Higgsfield had 6 credits. Owner chose free Blender.

## Study of Zack D Films (3 Dec 2026): 4,269 Shorts, median 14M views; top 10 downloaded and measured
- Titles: 3–6 words + ONE emoji (🤔 😨 😮 😱 😳). Patterns: "How X Works", "What Is X?", "Why You…", "How Strong Is
  Your X?", "What To Do If…". Body topics = 71 of the top 300 (stitches 255M, splinters 217M, blood vessels 158M,
  blown veins 138M, bone grafting 123M, uvula 114M, skin tag 104M, hair strength 98M).
- Voice starts at 0.00 s with no intro. First line = a situation: "When you get…", "If you get a…",
  "If you somehow…", "Have you ever wondered…". Often "most people think X. But actually…".
- 24–39 s, 68–118 words, 2.5–3.0 words/s, calm narrator.
- Story = a PROCESS chain in steps: "Once… Then… After… And over a few weeks…", ending on the outcome or a
  surprising scale ("…two to four times over").
- Visuals: mostly ONE continuous shot (0–4 cuts) with a slow push-in on the body part as the process happens
  (cut-away skin, x-ray inside, macro). Bright daylight, plain blue-sky gradient background, no dark rooms.
  Scale comparisons with familiar things (football field, map, Earth, pennies, SUV, whale).
- Character: plain realistic guy (blue tee, jeans, white sneakers), neutral; often only the arm/leg/face part shows.
- Captions: small white bold, 2–3 words, lower-middle, no highlight box.

## Our formula from now on (own style, not a copy)
- Hook question title + emoji; voice line 1 at 0.00 s; 25–30 s; ~75 words; process steps; twist ending.
- Mostly one continuous camera push on the body part with an inside/cut-away view; daylight + soft sky;
  2–4 cuts max. This is also FASTER: no full-room set, hide scalp hair in close-ups, fewer lights.
- Speed plan: keep ~/zb (venv, mpfb.zip, man.blend) in the sandbox and reuse; one runner script renders in
  14-min chunks back-to-back and then encodes with a fixed length (-t), never `apad` + `-shortest`
  (it ran forever); 8 samples + adaptive + denoise at 540x960 then lanczos upscale.
- yt-dlp works in the sandbox with HOME=/home/user and -f "bv*[height<=720]+ba/b" (for study only).

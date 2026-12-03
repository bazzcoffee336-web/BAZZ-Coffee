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

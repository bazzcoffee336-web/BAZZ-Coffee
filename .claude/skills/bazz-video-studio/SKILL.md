---
name: bazz-video-studio
description: The owner's video, editing, 3D and graphic-design studio rules and recipes. Use for any BAZZ video, ebook chapter video, 3D character (Blender/MPFB), animation, render, video edit, thumbnail, still or graphic, and before buying or adding any tool for that work.
---
# BAZZ video studio

## The owner's rules (always)
- **Premium only.** The owner rejects anything that looks cheap ("so ugly": a hand-modelled toy girl, a 2D cut-out puppet, snow-like sparkles, plastic skin, stiff poses). Check frames yourself before anything is sent.
- **Free only ($0).** Free, open tools and CC0 assets. Say up front if something would cost money (paid AI generators, credits, stock).
- **Voice only, no music** in the finished videos. Deliver a *silent* master; voice and text are added afterwards.
- **BAZZ look:** navy (#041a3d, backdrop #020c20) + gold (#e2b06e), cream/marble surfaces, soft studio light, warm gold rim lights.
- **Vertical 9:16** for chapter videos: 1080x1920, 30 fps, H.264 `yuv420p`, `+faststart`.
- **Keep agreed timing.** Once voice/text are timed to a clip (e.g. step 2 text at 5.75 s), later upgrades must keep the exact moves and frame timing.
- **Latest docs first** (CLAUDE.md): read the official docs/changelog of a tool before using it and say what you checked. If a download host is blocked, name the host and ask for it to be allowed.
- Deliver work-in-progress media on a `tmp-*` branch, never on `main`.

## Tools in the cloud container
- Blender as a Python module: `python3 -m venv venv && venv/bin/pip install bpy` (5.3 at the time of writing). No GPU: use **Cycles CPU**, 12-16 samples + denoise, `use_persistent_data`.
- MPFB (MakeHuman for Blender) from extensions.blender.org (2.0.18, 2026-10-10). Install headless with
  `bpy.ops.extensions.package_install_files(filepath=zip, repo='user_default', enable_on_install=True)` and
  run with `BLENDER_USER_RESOURCES=<scratch dir>` so nothing lands in the home config.
  Its asset packs live on `files.makehumancommunity.org` / `files2...` (were **blocked** here; ask for them to be allowed).
- FFmpeg 6.1 and ImageMagick 6.9 (`convert`) are installed.
- The environment "BAZZ website (Blender)" setup script installs: `yt-dlp` + `deno`, `blender-python` (bpy),
  and the studio tools in `/opt/studio` (run Python with `studio-python`): auto-editor, scenedetect,
  OpenTimelineIO, MoviePy, OpenCV, Pillow, rembg, faster-whisper, kokoro-onnx (+ models in `/opt/studio/models`), Inkscape; and `demucs`.
  No GPU here: Real-ESRGAN (upscaling) and RIFE (slow motion) are for the owner's PC.

### Studio tools, quick use
- **Captions / transcripts:** faster-whisper `WhisperModel('small', device='cpu', compute_type='int8', download_root='/opt/studio/models/whisper')`, `transcribe(path, word_timestamps=True)` -> write SRT for `bazz_edit.py`. Whisper has **no Kurdish**: Kurdish subtitles are written and checked by a person. `studio-python` sets `HF_HUB_DISABLE_XET=1` (the Xet download hosts are not allowed); `av` is pinned `<19` because PyAV 19 breaks faster-whisper 1.2.1.
- **Draft voice (English):** `Kokoro('/opt/studio/models/kokoro/kokoro-v1.0.onnx', '/opt/studio/models/kokoro/voices-v1.0.bin').create(text, voice='af_heart', lang='en-us')` -> 24 kHz audio. No Kurdish voice. ElevenLabs is better but costs credits: ask first.
- **Silence cutting:** `auto-editor in.mp4 --export resolve` gives a timeline for Resolve; plain run renders the tightened cut.
- **Cuts / pacing of references:** `scenedetect -i ref.mp4 detect-adaptive list-scenes` (fades are not counted as cuts).
- **Cut-outs:** `rembg.remove(PIL.Image)` (u2net model, downloaded on first use).
- **Timelines for Resolve:** build with OpenTimelineIO, export `.otio` / FCP XML; the owner opens it in Resolve.
- **Vector graphics:** `inkscape in.svg --export-type=png --export-width=1080`.
- **Voice/music separation:** `demucs --two-stems=vocals -o sep in.wav` -> `sep/htdemucs/<name>/vocals.wav` + `no_vocals.wav` (CPU-only PyTorch in `/opt/demucs`; about real time on CPU). Use it to clean music out of a voice recording (videos are voice-only).

## Tools on the owner's PC (read from the official sites, 2 Dec 2026)
- **DaVinci Resolve 21** (blackmagicdesign.com): free version = all 8-bit formats up to **Ultra HD 3840x2160, 60 fps**, with multi-user collaboration and HDR grading. Pages: Photo (new in 21), Cut, Edit, Fusion (VFX/motion graphics), Color, Fairlight (audio), Deliver. **Studio ($295)** adds the DaVinci AI Neural Engine (magic mask, text-based editing, speed warp, super scale, smart reframe, auto color), AI noise reduction, film grain, more Resolve FX/Fairlight FX (Voice Isolation, Music Remixer). New AI in 21: IntelliSearch, CineFocus, face refinement. Needs a GPU, Windows/macOS/Linux. It imports timelines from other editors (Final Cut Pro, Premiere, Media Composer) - so hand over edits as FCPXML/OTIO built here.
  Free-tool stand-ins for Studio-only AI: Demucs (voice isolation), rembg (masks for stills), Real-ESRGAN (super scale), RIFE (speed warp), faster-whisper (text-based search).
- **Prism** (prismdl.site, v1.2.17): free, open-source (MIT) download manager for Windows/macOS/Linux by FortoGraphy (github.com/FortoGraphy/prism-download-manager). Up to 32 connections per file, crash-safe resume, browser extension; video downloads use **yt-dlp + ffmpeg + deno** (installs and SHA-256-verifies them, keeps yt-dlp updated), so YouTube, Instagram, TikTok, X, Reddit, Vimeo etc. Logged-in downloads use the browser's cookies locally (no account, no telemetry). Young project: install only from its site/GitHub and check the SHA-256. Best route for **social videos that need a login**: the owner downloads with Prism on the PC and uploads the file here.

## Proven pipeline for a 3D character clip (scripts/)
Run each step as `venv/bin/python -I script.py <args>`.
1. `build1.py OUT.blend mpfb.zip`: MPFB human (female, ~21 y), stylising targets, MPFB expression units saved as `x_*` shape keys (smile = `x_mouth-corner-puller`, squint = `x_eye-*-slit`), default rig.
2. `build2.py IN.blend OUT.blend`: bakes shape keys (keeping `x_*`; new keys must get `value = 0`, and set `active_shape_key_index = 0` before bmesh edits), eyeballs + cornea on the eye bones, skin/lips/blush/nails via a colour attribute, brows/lashes/hair as **curve strands** (guides grown with gravity + BVH collision against body *and* top, 1-2k guides, ~40-50k clumped children, coherent wave phase from root position), hair follows head near the roots and chest further down (Geometry Nodes blend of two bone-parented empties), top/trousers made from the body mesh (cut, boundary-relax, smooth, push out, drape below the bust, folds), solidify placed **before** the armature (no even-offset: it spikes at bent elbows).
3. `scene.py IN.blend OUTDIR MODE SAMPLES PCT`: studio set, IK arms (lowerarm02 chain 4, twist bones lock x/z, pole empties), wrist Copy Rotation from the IK empty, finger poses, eye Damped Track to a look empty, keyed timeline, props baked to the hand while held, camera + lights. MODE `none` saves `scene.blend`; a frame list renders stills; `anim` renders the clip.
4. `preview.py`: quick face/half/side/back turnaround of the character.
`studio_reference.py` is the original navy/gold studio set.
v1 = shipped clip (tmp/girl3d_silent.mp4). v2 = paused premium upgrade (bigger eyes via eye-region sculpt, rounder face, iris streaks, front hair locks, cloth folds, beauty + hair lights): check close-ups before using it.

## Memory
Read references/bazz-memory.md first: the owner, likes and rejections, and the daily premium Reel pipeline.

## How we work (from the owner's sources; details in references/learned.md)
- **Scripts:** contrarian hook (first 3 s) -> real problem -> cause and effect -> one quotable punchline ->
  brief solution -> one-word comment CTA.
- **Production:** voice first (it sets shot lengths) -> 30-second sample -> fix stills before rendering video ->
  full render -> watch and listen to the whole thing once.
- **Blind critic after every render:** score stills only (never the script) on hook, story clarity,
  character rendering, acting, world, camera, light & colour, polish (1-10); fix the weakest axis, re-render.
- **Studying a reference video:** per shot, how it was made (11 types), what is layered on top, real vs
  generated footage, voice/music/effects, the narrative role of each shot; evidence for every claim,
  "to confirm" when unsure. Never start paid generation without the owner's yes.
- **Craft (3D and edits):** something moves on frame 0; one lens per film, no zooms, one eased curve per camera move;
  light with a motivated key + soft fill + visible practicals, dark corners; anticipation/overshoot/settle;
  actions land on their word (1-2 frames early); the call to action lives inside the scene; captions out of the
  top 12% and bottom 10%; stills -> preview -> final, estimate render time first, check the encoded file.
- **Sound effects:** only with the owner's OK (rule: voice only, no music); CC0 from Openverse, ducked under the voice.

## Lessons (avoid repeating these)
- Hands to face: place the **palm** on the cheek point with fingers toward the temple; fingertip contacts read as fists, centred palms as "covering the mouth".
- Contact points must follow the head: compute them at rest, then transform by `head_pose @ head_rest.inverted()` for that frame.
- Looking down at a prop: move the look target only ~15° low and nod the head; full eye rotation hides the iris behind the lid.
- Hair: send it behind the shoulders (or onto the chest) and keep it off the arm paths; interpolating children between guides on opposite sides of the parting puts strands across the face.
- Light: start low (AgX, exposure about -0.35); bright pastel scenes look cheap. Use a beauty light by the camera for eye catchlights and warm rims for the hair.
- Test cheaply: stills at 50% / 12 samples, then a whole-clip pass at 37% / 4 samples, then the final render.

## Edit template: scripts/bazz_edit.py (FFmpeg only)
Silent master + optional voice + optional SRT -> finished 1080x1920 chapter video:
navy/gold intro card (title in Playfair Display, chapter in Inter, gold rule drawing itself) ->
master with burned-in captions -> BAZZ outro card (brand + bazzbooks.store), 0.5 s crossfades.
```
python3 scripts/bazz_edit.py --video master.mp4 --voice voice.wav --srt captions.srt \
  --chapter "Chapter 2 · The Gentle Cleanse" --out final.mp4      # add --rtl for Kurdish captions
```
- Voice and caption times are relative to the **master**; the script shifts the voice by the intro, so lines timed to the master stay in sync. It prints where the master starts.
- Voice is levelled to -16 LUFS (EBU R128 `loudnorm`), no music; a silent stereo track is added when there is no voice.
- Captions: SRT is converted to ASS at 1080x1920 (pixel units; FFmpeg's `force_style` on SRT mis-places them), centred in the empty backdrop above her head (`--cap-pos bottom` for other footage). Kurdish/Arabic script uses Noto Sans Arabic and renders right-to-left.
- Fonts (OFL) come from Google Fonts on first run, cached in `~/.cache/bazz-fonts`.
- Options: `--title`, `--brand`, `--cta`, `--intro`, `--outro`, `--crf`.

## Delivery
- Final: 720x1280 render, Lanczos-upscaled with `ffmpeg -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an`.
- Also 2-3 stills (`-q:v 2` JPG) of the key moments.

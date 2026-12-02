# Learned from the owner's sources (2 Dec 2026)

## 1. Reverse-engineering a reference video (the "rea-video" skill)
The owner shared the rea-video skill (Claude Code plugin). It is also offered in sessions as
`anthropic-skills:rea-video`. Its own CLI (`rea-video`) was not in the zip, so apply the method by hand:
- **Per shot, say how the picture was made**, choosing from 11 types: live action, film/TV clip, AI video,
  digital human, 3D render, 2D animation, stop motion, code/template render, screen recording,
  still photo with push/pan, freeze frame. For live action, also note AI edits (face swap, lip sync, restyle).
- **List what is layered on top:** subtitle timing and style (colour, outline, keyword highlight, entrance),
  styled text, titles, stickers/GIFs, picture-in-picture, and which sound effects hit which on-screen event.
- **Real footage vs generated:** real pixels (photos, screenshots, recordings) must come from the original files;
  products/logos inside AI or 3D shots are reference images to prepare.
- **Sound:** voice (TTS or human), music (style/BPM/sections), effects (time + the event they hit),
  whether cuts land on the beat. Say whether music is AI-made or library, and mark "to confirm" if unsure.
- **Live action:** shot size, camera position, light (key direction, soft/hard, fill, rim), grade, cut rhythm.
- **Narrative line:** give each shot a role (hook, context, info, proof, turn, conclusion, call to action,
  mood) and the one point it makes. Advise keeping the line and swapping in BAZZ's own examples.
- **Evidence for every claim**; write "to confirm (70% AI)" instead of guessing.
  Don't judge by style alone: cartoon 3D can be AI or Blender (check warping, flicker, stable geometry).
  Missing metadata is not proof of "not AI" (platforms strip it).
- **Never start paid generation** (capsule-cinema, ChatCut, ElevenLabs) without the owner's yes.
Our free version: yt-dlp -> scenedetect (cuts) -> ffmpeg frames per shot (first/mid/last) -> look at frames ->
faster-whisper (timed words) -> demucs (voice vs music) -> write the breakdown in the structure above.

## 2. Scroll-stopping script framework (short videos)
1. **Contrarian hook** in the first 3 s: "You don't have X problem. You have Y problem."
2. **Reveal the real problem** behind the symptom, simply.
3. **Cause and effect**, concrete, no vague lines.
4. **The punchline**: one short, quotable line (e.g. "Editing decorates. Structure converts.").
5. **Position the solution** briefly; don't over-explain.
6. **One-word comment CTA**: "Want the routine? Comment 'RESET'." (comments signal engagement).
BAZZ use: chapter-video voice scripts follow this shape; the punchline goes on screen; the CTA keyword
can be the chapter's theme. Kurdish versions keep the same structure.

## 3. "The Crew" (GennaroAI): studio-style production with agents
- Don't make a film from one giant prompt: split it into departments (showrunner, camera, characters,
  animators per scene, lighting, sound, integrator, frame checker, **blind critic**), each owning only its
  own files and leaving requests in notes/.
- **Voice first:** generate/record the narration before animating; it sets every shot's length.
- **30-second sample before the full film**; **fix stills before rendering video** (seconds vs minutes).
- Deterministic render: the film is one function of time (renderFrame(t)), fixed seeds, so frames render in
  any order and every version is reproducible. (Our Blender scenes are the same: keyed, seeded, re-renderable.)
- **Blind critic:** judge only stills, never the script, on 8 axes 1-10: hook, story clarity, character
  rendering, acting, world, camera, light & colour, polish; name the 3 changes that raise the score most.
  **Fix the weakest axis each round**, re-render, repeat (their film went 6.5 -> 9.1 in four rounds).
- The integrator rejects blank/broken frames; make every error stop the render.
- Captions go where the action isn't; check character layout on a still first; small changes
  (caption, crop, variant) are just ffmpeg; **watch and listen to the whole video once before delivery**.
- Cost: best model only for direction/taste; repetitive work on cheaper models; stop agents between rounds.
- (Their paid community/agent kit is an upsell; not needed.)

## 4. Free sound tools for Claude-made videos (VEDD.AI)
- **Openverse API** (api.openverse.org/v1/audio/?q=whoosh&license=cc0): 5.2M openly licensed audio files,
  no key (about 20 searches/min, 200/day). Use **CC0** only (CC BY needs credit, CC BY-NC is non-commercial:
  skip for BAZZ). Save sfx/credits.json (title, creator, licence, URL) for every file.
- **Real SFX** skill (github.com/Clipwing/skills, skills/real-sfx): places library sounds on cue points,
  ducks them under the voice, outputs MP4 + separate SFX WAV + report.
- **earshot** (github.com/Leonxlnx/earshot, MIT, CPU; ~1.1 GB models): lets the agent "hear" a mix:
  timeline, critique with timestamped fixes, loudness/timing measure; can also synthesise sounds.
- Workflow: render with a cue list -> fill a CC0 library -> place effects on cues ducked under the voice ->
  critique/measure -> fix anything >2 frames off or louder than the voice.
- **BAZZ rule check:** the owner wants **voice only, no music**. Sound effects are not music, but ask the
  owner before adding any; if yes, keep them subtle and CC0. Not installed yet (hosts: api.openverse.org and
  the file hosts, e.g. upload.wikimedia.org, cdn.freesound.org, need allowing).

## 5. "3D Animator" skill (code-only cinematic 3D: three.js rendered frame by frame in headless Chrome)
Shared as 3d-animator.zip (SKILL.md + references + a starter kit + recipes: flight-deck, departure-board,
ten-looks with 50 shader looks). Not installed or run here yet (needs the owner's OK to run third-party code;
Node 20+, puppeteer + three.js, ffmpeg; slow without a GPU). The craft rules apply to our Blender work too:
- **Every frame is a pure function of time** (no clocks, no unseeded randomness, no state between frames):
  any frame renders alone, one shot can be re-rendered and spliced. Seek test: a single re-rendered frame must
  match that frame of the MP4 (PSNR > 40 dB).
- **Quality from sub-frames** (motion blur over a 180° shutter, depth of field on a lens disc, jittered lights for
  soft shadows, sub-pixel AA). n=16 stills, 4-8 previews, 48 final. (Cycles does this per sample.)
- **Camera:** one lens (vertical FOV) for the whole film, never zoom: 35-40° = product feel, 50-55° = "in the room".
  Each move = one Bezier rail + one eased progress value; the look-at target blends with the same value.
  Curved paths (dolly + slight orbit) read as a real operator. Hold 0.3-0.5 s at the start/end of a move,
  cut on motion, measure camera speed per frame and smooth spikes. Small apertures (4-10 mm at desk scale);
  huge blur = miniature. End on a slow push into the hero object.
- **Light like a real room:** one strong key with a reason (sun through blinds: slats between sun and set paint
  stripes = instant cinematic), a cool soft sky fill, visible practicals (lamp, screen) that switch on with a
  flicker + a click sound, 200-400 dust motes drifting 12-40 mm/s in the beam. Dark corners are good; flat is
  the enemy. Off-white not pure white; roughness matters more than colour. Never leave a window blank.
  Render linear HDR, grade once: tiny chromatic fringe, ACES, vignette, fine grain; bloom only above 1.
- **Motion:** anticipation -> action -> overshoot -> settle (damped spring); heavy things start and stop slow;
  squash keeps volume; landings jiggle what they land on; secondary motion small and phase-offset per object;
  stagger groups 2-4 frames; every action starts on its word or 1-2 frames before it; leave a 6-10 frame
  breath after a big moment.
- **Hook: something moves on frame 0.** A test cut that opened on a still lost ~80% of viewers by second 3.
  A squishy pop-in (grow in 0.25 s, squash on landing, next object 0.2 s later) beats a busy assembly.
- **The ask lives inside the scene** (a screen types "COMMENT <keyword>"), not a sticker on top; also put it in
  the post caption's first line.
- **Sound:** voice first at natural speed (never time-stretch; re-take a bad word); word timings -> word-by-word
  captions (Whisper lands ~0.15-0.3 s early: check against the loudness curve); one effect per visible action,
  1-8 kHz content so it survives phone speakers; effects bus peaks < -10 dBFS; master -14 LUFS, -1.5 dB peak;
  listen on a phone. (BAZZ: voice only unless the owner OKs effects.)
- **Captions:** keep out of the bottom 10% and top 12% (phone app UI); highlight 1-2 key words.
- **Render discipline:** stills -> fast preview -> final; estimate time from 30 frames before a long render;
  check the encoded file (frame count, duration, `blackdetect`), read the log for shader errors,
  re-render only the changed range.
- **Presenting a 16:9 film as a reel:** film a laptop playing it with a phone (real light, real hand), or
  composite into a laptop photo with real phone shake; titles stay still; never fake wobble.
- **Mistakes to avoid:** rebuilding when a small change was asked; mixing camera/prop changes into a lighting
  pass; tuning numbers instead of judging by eye; speeding up the voice; sub-bass whooshes; raising the master
  to fix one quiet effect; copyrighted clips/logos; caches that remember the last frame.

## 6. "Vault" recipe (14.9 s comment-game reel)
- One continuous macro shot of a vault door; the voice says "Watch the dial... There... There... Got it" and never
  says the digits: **the call to action is the game** (viewers rewatch to find 3 numbers and comment them).
- Rules that keep the game honest: no other numerals anywhere, nothing keeps a found digit on screen, the cover
  frame shows no answer, three rests only, each rest held 18-19 frames on its word.
- Everything (dial angles, ticks, lamps, camera) is computed from the word times, so a new voice take only needs
  new word times. 26 camera moves (3-7 frame snaps, drifting holds, one accelerating dive); one calm stretch
  where the reading must happen.
- Sound: one clack 0.06 s **before** each landing word; a continuous ratchet measured against the music (it was
  inaudible 17 dB under the bed); voice uncut on top.
- BAZZ idea: a skincare "watch closely" reel, e.g. the order of three products is shown but never said,
  viewers comment the order.

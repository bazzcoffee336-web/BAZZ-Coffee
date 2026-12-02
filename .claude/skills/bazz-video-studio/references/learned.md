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

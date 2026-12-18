---
name: video-review
description: Use before handing Ross any video draft (Wrapped shorts, event highlights, launch videos). Gemini watches the video with sound and lists timestamped fixes, plus local checks for clipped/repeated words, dead air and personal data on screen. Triggers - "review the video", "check this edit", any render in ~/community-video.
---

# Video review

**First run the toolkit gate** (`~/community-video/vtk/README.md`, rules in `~/community-video/RULES.md`):
`~/community-video/tools-venv/bin/python ~/community-video/vtk/preflight.py DRAFT.mp4 --project P/project.yaml --voice VOICE --ass CAPS.ass [--final]`.
It must exit 0 (export spec, A/V drift, loudness, dead air, doubled or banned words, names, cards over faces, cuts inside words).
Easiest: `vtk/review_all.py DRAFT.mp4 --project ... --voice ... --ass ...` runs preflight + this review into one must-fix list. Then write `vtk/critique.py` for the version. Sign-off stages (words, stills, demo) come before any final render.

After EVERY iteration (Ross, 18 Dec): preflight + review_all (Gemini), then `vtk.review_pack VIDEO DIR` and one agent writing persona reviews (Gen Z scroller, corporate-humour millennial, Spotify comms/brand, CS/Community teammate, Community Star, generic employee-creator programme lead; never a real named person). Skip the persona agent for tiny tweaks. Verify every claim against frames before relaying: 1 fps sheets miss word-timed cards and Gemini often invents missing captions/cards/music.

Run on every draft **before** telling Ross it's ready. Fix the "must" items and re-run; he should only ever catch taste issues.

```bash
~/.venvs/video/bin/python ~/.claude/skills/video-review/review.py DRAFT.mp4 \
  --voice VOICE_ONLY.mp4_or_wav \
  --brief "60s TikTok: Ourpodfather guesses his Wrapped, then reveals" \
  [--script script.txt] [--model gemini-3.1-pro-preview] [--no-gemini]
```

What it does:
1. **Gemini watches it** (Vertex AI, project `spotify-community`, location `global`, default `gemini-3.1-pro-preview`,
   the best model the project has; `gemini-2.5-pro` and `gemini-3.5-flash` also work). It sends a 480p copy, about 18k tokens a
   minute, which costs pennies per review. Spotify's cloud project, not a consumer app. Ask Ross before sending footage with
   members' or colleagues' faces.
2. **Words check:** faster-whisper on the final mix; flags any phrase that plays twice back to back (cut overlap).
   It mishears names (Blomqvist, Böhmer), so only flag those when something's clearly wrong.
3. **Pauses:** `silencedetect` on the voice-only track. Always pass `--voice`, because the music hides gaps in the full mix.
4. **Frames:** a one-frame-per-second contact sheet in `<video>_review/frames_1s.jpg`. Open it with Read and check for
   email addresses, notification shades, status bars and text off the edge.

**Verify every Gemini claim yourself before acting or relaying** (first test, 2 Dec: it said there was no music when
there was, and claimed a notification shade that the frame sheet showed wasn't there). Its pacing, timing and
ideas notes are the useful part. `--ideas` adds a Google-Search-grounded "what would make this amazing" pass; its
source links can be vague, so check them before quoting.

Writes `<video>_review/review.md`. Ross's editing rules are built into the prompt; see memory
`feedback-short-video-editing.md` for why each one exists.

Tools in `~/.venvs/video`: `google-genai`, `auto-editor` (dead-air removal: `auto-editor in.mp4 --margin 0.1s`).
Video build engine example: `~/community-video/guess-wrapped/build3.py` (word-safe cuts on the real audio envelope).

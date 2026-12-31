---
name: ross-video-style
description: Use at the START of any edit, render or review of Ross's TikTok/Reels/Shorts/Bandmate Voices videos (anything in ~/community-video), and whenever Ross gives video feedback ("I don't like...", "make it...", "too busy", "perfect"). Loads his rulebook, house style and fixed sound kit, and saves every note he gives back into them so mistakes never repeat.
---

# Ross's video style (load first, learn last)

## 1. Load (before writing any edit code)
Read all three, every time:
- `~/community-video/RULES.md`: rulebook (process, cuts, bans, captions, sound, placement, review loop)
- `~/community-video/vtk/style.yaml`: house style values (fonts, colours, captions, cards, music)
- `~/community-video/assets/sfx-kit/kit.yaml`: the ONLY sounds to use, mapped to moments, with mix levels
Then the project's own RESUME.md / memory note if there is one.

## 2. Build
- Voice first: `tools-venv/bin/python vtk/clean_voice.py RAW.mp4` on every Ross recording (local, nothing uploaded).
  Adobe Podcast Enhance is the optional better-quality route for non-embargoed clips; Ross uploads it himself.
- SFX: pick by moment from kit.yaml, at its dB, max one per ~2 s, never over the next word. Need a sound
  that isn't in the kit? Ask Ross, then add it to kit.yaml.
- 540p previews until Ross says go (8-bit yuv420p).

## 2b. Save time
Follow "Time savers" in RULES.md: timing lock, then storyboard stills, then beat clips (re-render only changed beats), then a fresh-agent frame check.

## 3. Check
Run the RULES.md review loop (preflight, review_all, persona pack for bigger changes). Verify every claim against frames.

## 4. Learn (after EVERY round of Ross's notes) - the important part
For each note Ross gives:
1. Fix it.
2. Write it down where it belongs, as a one-line rule with the date and why:
   - general rule -> RULES.md (right section)
   - a value (size, colour, timing) -> style.yaml
   - a sound he disliked/liked -> kit.yaml (`rejected:` or swap the file)
   - one-video-only -> the project's RESUME.md
3. If he says something worked ("perfect", "love this"), record WHAT worked in RULES.md "What landed".
4. Tell Ross in one line which rule you added.
Never add a rule that contradicts an existing one; update the old one instead.

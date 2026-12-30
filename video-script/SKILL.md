---
name: video-script
description: Use when Ross wants video ideas, a TikTok/Reels/Bandmate Voices script, a trend check, or a plan for something to film ("video idea", "what should I film", "script this", "plan my video", "what's trending"). Researches current TikTok trends and content gaps for his niche, then turns HIS idea or voice note into a timed beat sheet, shot list and project.yaml with vtk/plan.py. Never invents his jokes.
---

# Video ideas → script → plan (Ross / Ourpodfather)

Read `~/community-video/RULES.md` and `~/community-video/vtk/style.yaml` first.

**No slop (Ross, 18 Dec):** ideas come from his real life, work and footage. I suggest angles and trend formats
and tighten HIS words; I never write jokes from scratch or generate images or people. If a viewer could tell AI made it, don't.

## 1. Ideas (when he asks what to film)
1. **Trends now:** WebSearch "TikTok trends this week" (trackers: virlo.ai weekly, tryvolume.app monthly) and point Ross at
   TikTok Creative Center (ads.tiktok.com/creative/creativeCenter, filter United Kingdom, last 7 days) in his Chrome for
   sounds and hashtags. Trends last about 2 weeks; say the date of every number, and that trackers are marketing sites.
2. **His pillars:** Spotify-insider humour (safe, public facts only; the "I work at Spotify" line), the community and the Stars,
   Scottish music (SAY Awards, Glasgow), podcasts and his podcast mic, events he films (games night, launches), Wrapped season.
3. **Gaps:** look for what's missing in his niche: real-employee, lo-fi, funny takes on music-tech life, versus polished brand posts;
   Scottish music-scene creators doing awards and backstage content; behind-the-scenes of running a big online community.
4. Give **5 ideas**, each: trend/format + why now (dated), hook line idea for HIM to say his way, gag slots (vtk/gags.py),
   what he'd film (about 30 min), risk check (confidential? names? members' faces? Khoros?).

## 2. Script (from his idea or voice note)
- Voice note: transcribe with `vtk/engine.transcribe` and keep his phrasing. Tighten: cut filler, reorder, hook first.
- Write `<project>/script.md` in vtk/plan.py format: `HOOK:` (spoken Spotify disclosure, funny), `BEAT:` lines, `END:`,
  and cues `[CARD: kicker | big | sub]` `[GAG: block_hit|level_up|achievement|combo N|hearts|freeze]` `[SFX: ding]` `[SHOT: ...]` `[TITLE: ...]`.
- Under 150 spoken words (60 s at 2.7 words/s). Gags on real moments only, about 8 s apart.

## 3. Plan
`~/community-video/tools-venv/bin/python ~/community-video/vtk/plan.py <project>/script.md`. Fix every check it lists,
show Ross the plan.md (beats, shot list, "words heard"). That is sign-off 1 (words): `vtk/signoff.py approve P/project.yaml words`.
Then he films; the edit goes through vtk (vo_cut, cards, gags, preflight, review_all).

## Script craft (added 21 Dec 2026, after the S4D script v1 flopped)
Read before writing any script or hook:
- `references/tiktok-hook-formulas.md`: 10 three-layer hooks (spoken line, on-screen text, opening visual). Spoken and on-screen text are worded differently, because many people watch muted.
- `references/tiktok-voice-rules.md`: banned phrases ("honestly?", "game-changer", "No X. No Y. Just Z."), one breath per line, 3–7 word cards, one ask.

Structure every script like this (methods from short-form-script, viral-short-form and PostOnce tiktok-script-generator):
1. **One takeaway** written down first. If you can't write a clean hook for it, the idea is weak, so fix the idea.
2. **Hook 0–3 s:** one promise made by all three layers. No intro, no logo.
3. **Stakes 3–8 s:** why it matters to the viewer, in one line.
4. **Build-up:** 3–5 beats joined by "but/so", never "and then". Something rises with each beat (scale, surprise, stakes). Change the shot, card or punch-in every 2–4 s.
5. **Second hook at about 60%**, where people start swiping away.
6. **Payoff:** deliver what the hook promised. Ross's personal moment works best here, not in the opening.
7. **One ask** (an easy comment question), with the last line looping back to the hook's word.
- Give 5+ alternative hooks across different formulas, and tell Ross to film 2–3 and keep the one that holds best in the first 3 s.
- Positive framing for work topics: lead with what's new, not old limits (Ross, 21 Dec).
- Never invent numbers, results or quotes. Fact-check every claim against its source.

## 4. Storyboard + art direction (added 30 Dec 2026, after "visuals are bland" reviews)
Borrowed from koda-stack (storyboard/art-direction agents), ai-video-storyboard-skill (per-shot fields) and
agent-video-toolkit (brand packs). Do this BEFORE any render, between the beat sheet and Blender/compositing.
1. **Brand pack first.** Pick or write `<project>/brand.yaml`: palette, fonts (Spotify Mix weights), caption style,
   card/pill style, transition type, SFX palette, music track. Reuse an existing pack where one fits (e.g. a report's own look).
2. **Storyboard table**, one row per 1.5-2 s: `time | spoken words | framing (wide/mid/close, Ross L/C/R) | main visual |
   on-screen text (3-7 words) | motion (push-in, whip, shake, count-up) | transition | SFX`. Something changes every row;
   no static hold over 2 s; punch-in on every punch word.
3. **Literal visual per joke** (gag cut, prop, b-roll, UI mock). If Ross can't film it, plan how we make it (3D/composite).
4. **Intro budget:** 4+ visual beats in the first 8 s, each on a spoken word. Open on the strongest visual, not a title.
5. **Stats:** one headline number per beat, full-screen count-up; cards are a 0.5 s flash, not wallpaper.
6. **Offer 3 visual directions** (brand-native kinetic type / phone-UI POV / sticker chaos) from the same timeline; Ross picks after filming.
7. **Review blind:** Gemini once with NO context, once with context, plus personas; verify claims against frames.

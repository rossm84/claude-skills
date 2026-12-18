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

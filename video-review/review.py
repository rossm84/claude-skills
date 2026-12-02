#!/usr/bin/env python3
"""Review a video draft before Ross sees it: Gemini watches it (picture + sound) and lists what to fix, with
timestamps; plus local checks (words repeated/missing, dead air, one frame per second for privacy).

Usage:  ~/.venvs/video/bin/python ~/.claude/skills/video-review/review.py VIDEO [--script FILE] [--voice WAV]
        [--brief "what the video is for"] [--model gemini-3.1-pro-preview] [--out DIR]
Writes DIR/review.md (default: next to the video, <name>_review/) and prints it."""
import argparse, json, os, re, subprocess, sys, tempfile

TOOLS_PY = os.path.expanduser('~/community-video/tools-venv/bin/python')   # faster_whisper lives here
RULES = """Ross's rules for his short social videos (from past drafts he rejected):
- Under 60 seconds for TikTok/Reels, tight, a hook (text on screen) in the first 1-2 seconds.
- No word may be clipped at the start or end, and no word may play twice across a cut. No dead air between clips (>0.5s).
- Natural storytelling lines shouldn't have jarring jump cuts inside them.
- Music: continuous under the whole video, never cutting in and out; clearly quieter than the voice (ducked); not cheesy.
- Transitions (rewind / fast-forward etc.) need to read clearly: about 1.5-2s, smooth, not janky.
- Captions: short (about 3 words), never running off the frame, correct spellings, in sync with speech.
- Pop-up cards appear on the word they refer to, not before. Titles fit the frame.
- Ross's OWN surname must never be spoken or shown (he's 'Ross' or his handle). Artist, song and band names are fine and
  expected. No email addresses, notification shades, internal tools or other people's personal data on screen; the
  Spotify app's own header in a cropped screen recording is fine.
- Deliberate freezes (e.g. a freeze frame with a stamp) are not dead air.
- Fun, funny, energetic; the joke is on Ross, never on Spotify or its features."""

PROMPT = """You are a sharp short-form video editor reviewing a draft before it's posted. Watch the whole video with
the sound on. {brief}

{rules}
{script}
List every concrete problem you can see or hear, with the exact timestamp (m:ss.s). Check especially: clipped or
repeated words at cuts, pauses, music level and continuity, caption errors or overflow, transition quality, pacing
(where it drags, where it rushes), anything on screen that shouldn't be (personal data, notifications), and whether
the hook and ending land. Then give the 3 changes that would improve it most.

Reply as JSON only: {{"overall": "<2 sentences>", "length_s": <number>, "issues": [{{"t": "m:ss.s", "severity":
"must"|"should"|"nice", "what": "...", "fix": "..."}}], "top3": ["...", "...", "..."]}}"""


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


def duration(p):
    return float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).stdout or 0)


def gemini(video, model, brief, script):
    from google import genai
    from google.genai import types
    small = os.path.join(tempfile.mkdtemp(), 'review.mp4')     # 480p copy: same content, fraction of the tokens
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'scale=-2:854', '-c:v', 'libx264', '-crf', '28', '-preset',
        'fast', '-c:a', 'aac', '-b:a', '96k', small])
    c = genai.Client(vertexai=True, project='spotify-community', location='global')
    text = PROMPT.format(brief=brief or '', rules=RULES,
                         script=f"\nThe intended script/words:\n{open(script).read()}\n" if script else '')
    r = c.models.generate_content(
        model=model,
        contents=[types.Part.from_bytes(data=open(small, 'rb').read(), mime_type='video/mp4'), text],
        config=types.GenerateContentConfig(temperature=0.2, response_mime_type='application/json'))
    try:
        return json.loads(r.text)
    except Exception:
        return {'overall': r.text[:2000], 'issues': [], 'top3': []}


IDEAS = """You're a top short-form creative director. Watch this draft, then research (use Google Search) what is working
right now ({month}) for this kind of video on TikTok and Instagram Reels: formats, hooks, trending edits, sounds, captions
and comment-bait endings, especially around Spotify Wrapped. {brief}
Ross's constraints: {rules}
Give the ideas that would make THIS video amazing, using the footage it already has where possible. Be specific and
practical (what to change, at what timestamp, why it works now). Rank them by impact. Reply as JSON only:
{{"ideas": [{{"idea": "...", "where": "m:ss or whole video", "why": "...", "effort": "low"|"medium"|"high"}}],
"hook_options": ["...", "...", "..."], "caption": "...", "sources": ["url", "..."]}}"""


def ideas(video, model, brief):
    import datetime
    from google import genai
    from google.genai import types
    small = os.path.join(tempfile.mkdtemp(), 'review.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'scale=-2:854', '-c:v', 'libx264', '-crf', '28', '-preset',
        'fast', '-c:a', 'aac', '-b:a', '96k', small])
    c = genai.Client(vertexai=True, project='spotify-community', location='global')
    text = IDEAS.format(month=datetime.date.today().strftime('%B %Y'), brief=brief or '', rules=RULES)
    r = c.models.generate_content(
        model=model, contents=[types.Part.from_bytes(data=open(small, 'rb').read(), mime_type='video/mp4'), text],
        config=types.GenerateContentConfig(temperature=0.6, tools=[types.Tool(google_search=types.GoogleSearch())]))
    raw = r.text or ''
    m = re.search(r'\{.*\}', raw, re.S)
    try:
        return json.loads(m.group(0)) if m else {'ideas': [], 'raw': raw}
    except Exception:
        return {'ideas': [], 'raw': raw[:3000]}


def transcript_check(video):
    """Words the speech model hears in the final mix; flags any 1-3 word phrase that repeats back to back."""
    wav = os.path.join(tempfile.mkdtemp(), 'a.wav')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-ac', '1', '-ar', '16000', wav])
    code = f"""
import wave, numpy as np, json
from faster_whisper import WhisperModel
w = wave.open({wav!r}); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel('small', device='cpu', compute_type='int8')
ws = [(round(x.start, 1), x.word.strip()) for s in m.transcribe(a, language='en', word_timestamps=True)[0] for x in s.words]
print(json.dumps(ws))
"""
    r = sh([TOOLS_PY, '-I', '-c', code], cwd=tempfile.gettempdir())
    try:
        ws = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return '', []
    norm = [re.sub(r'[^a-z0-9]', '', w.lower()) for _, w in ws]
    reps = []
    for n in (1, 2, 3):
        for i in range(len(norm) - 2 * n + 1):
            if norm[i:i + n] == norm[i + n:i + 2 * n] and all(norm[i:i + n]) and norm[i] not in ('very', 'i', 'the', 'a'):
                reps.append(f"{ws[i][0]:.1f}s: '{' '.join(w for _, w in ws[i:i + n])}' twice")
    return ' '.join(w for _, w in ws), sorted(set(reps))


def silences(path, db=-40, d=0.45):
    r = sh(['ffmpeg', '-i', path, '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'])
    st = re.findall(r'silence_start: ([\d.]+)', r.stderr)
    en = re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', r.stderr)
    return [(float(a), float(dd)) for a, (_, dd) in zip(st, en)]


def frames(video, out):
    """One frame per second as a contact sheet (for checking personal data, notifications, overflowing text)."""
    sheet = os.path.join(out, 'frames_1s.jpg')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'fps=1,scale=120:-2,tile=10x10', '-frames:v', '1', sheet])
    return sheet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--script')
    ap.add_argument('--voice', help='voice-only track (finds pauses the music hides)')
    ap.add_argument('--brief', default='')
    ap.add_argument('--model', default='gemini-3.1-pro-preview')
    ap.add_argument('--out')
    ap.add_argument('--no-gemini', action='store_true')
    ap.add_argument('--ideas', action='store_true', help='also research what would make it amazing (Gemini + Google Search)')
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.video)[0] + '_review'
    os.makedirs(out, exist_ok=True)
    L = [f"# Review: {os.path.basename(a.video)}", f"Length: {duration(a.video):.1f}s"]
    if not a.no_gemini:
        try:
            g = gemini(a.video, a.model, a.brief, a.script)
            L += ['', f"## {a.model} watched it", g.get('overall', '')]
            for i in sorted(g.get('issues', []), key=lambda x: {'must': 0, 'should': 1}.get(x.get('severity'), 2)):
                L.append(f"- **{i.get('t')}** [{i.get('severity')}] {i.get('what')} → {i.get('fix')}")
            if g.get('top3'):
                L += ['', 'Top 3:'] + [f"{n}. {x}" for n, x in enumerate(g['top3'], 1)]
        except Exception as e:
            L += ['', f"## Gemini review failed: {e}"]
    if a.ideas:
        try:
            g = ideas(a.video, a.model, a.brief)
            L += ['', '## Ideas to make it amazing (researched now)']
            for n, i in enumerate(g.get('ideas', []), 1):
                L.append(f"{n}. **{i.get('idea')}** ({i.get('where')}, effort {i.get('effort')}): {i.get('why')}")
            if g.get('hook_options'):
                L += ['', 'Hook options:'] + [f"- {h}" for h in g['hook_options']]
            if g.get('caption'):
                L += ['', f"Caption: {g['caption']}"]
            if g.get('sources'):
                L += ['', 'Sources:'] + [f"- {u}" for u in g['sources']]
            if g.get('raw'):
                L += ['', g['raw']]
        except Exception as e:
            L += ['', f"## Ideas failed: {e}"]
    words, reps = transcript_check(a.video)
    L += ['', '## Words (speech model on the final mix)', 'Repeated across a cut: ' + ('; '.join(reps) if reps else 'none'),
          '', words]
    sil = [s for s in silences(a.voice or a.video, -40 if a.voice else -45) if s[1] >= 0.45]
    L += ['', f"## Pauses ≥0.45s ({'voice track' if a.voice else 'full mix: music can hide gaps, pass --voice'})"]
    L += [f"- {s:.1f}s for {d:.2f}s" for s, d in sil] or ['- none']
    L += ['', f"## Frames: {frames(a.video, out)} (one per second: check for emails, notifications, overflow)"]
    open(os.path.join(out, 'review.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()

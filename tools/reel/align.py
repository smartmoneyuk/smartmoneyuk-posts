#!/usr/bin/env python3
"""Force-align a voice recording to its script with the bundled pocketsphinx model.
usage: align.py audio.m4a script.txt out.json
Writes [{"w": original word, "s": start sec, "e": end sec}, ...] in script order.
Needs: pip install pocketsphinx (ships its own en-US model, no download)."""
import sys, re, json, subprocess, tempfile, os
from pocketsphinx import Decoder

audio, script, out = sys.argv[1:4]
text = open(script).read()
orig = re.findall(r"[A-Za-z0-9£%']+(?:[-'][A-Za-z0-9]+)*", text)

tokens, owner = [], []
for i, w in enumerate(orig):
    for part in w.lower().replace('£', '').split('-'):
        part = part.strip("'")
        if part:
            tokens.append(part); owner.append(i)

with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, 'a.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 's16le', raw], check=True)
    d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL')
    d.set_align_text(' '.join(tokens))
    d.start_utt(); d.process_raw(open(raw, 'rb').read(), full_utt=True); d.end_utt()
    segs = [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg()
            if s.word not in ('<s>', '</s>', '<sil>', '(NULL)') and not s.word.startswith('[')]

if len(segs) != len(tokens):
    sys.exit(f'alignment failed: {len(segs)} segments for {len(tokens)} tokens')
res = []
for (s, e), i in zip(segs, owner):
    if res and res[-1]['i'] == i:
        res[-1]['e'] = round(e, 2)
    else:
        res.append({'i': i, 'w': orig[i], 's': round(s, 2), 'e': round(e, 2)})
for r in res:
    del r['i']
json.dump(res, open(out, 'w'))
print(f'{len(res)} words, speech ends at {res[-1]["e"]}s')

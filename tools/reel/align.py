#!/usr/bin/env python3
"""Force-align a voice recording to its script with the bundled pocketsphinx model.
usage: align.py audio.m4a script.txt out.json
Writes [{"w": original word, "s": start sec, "e": end sec}, ...] in script order.
Words the dictionary doesn't know are spelled out via SPOKEN, split into known parts,
or (last resort) left out of the alignment and given times between their neighbours.
Needs: pip install pocketsphinx (ships its own en-US model, no download)."""
import sys, re, json, subprocess, tempfile, os
import pocketsphinx
from pocketsphinx import Decoder

SPOKEN = {'2002': 'two thousand and two', '2011': 'twenty eleven', '2022': 'twenty twenty two',
          '2026': 'twenty twenty six', '2027': 'twenty twenty seven', 'turn2us': 'turn to us',
          'entitledto': 'entitled to', 'ofgem': 'of gem', 'hmrc': 'h m r c', 'ns&i': 'n s and i',
          'nhs': 'n h s', 'isa': 'eye sa', 'ppc': 'p p c', 'uk': 'u k', 'gov': 'gov'}

audio, script, out = sys.argv[1:4]
text = open(script).read()
orig = re.findall(r"[A-Za-z0-9£%&']+(?:[-'][A-Za-z0-9]+)*", text)

dic = set()
with open(os.path.join(os.path.dirname(pocketsphinx.__file__), 'model', 'en-us', 'cmudict-en-us.dict')) as f:
    for line in f:
        dic.add(line.split(' ', 1)[0].split('(')[0])

def known(w):
    return w in dic

def spell(part):
    if known(part): return [part]
    if part in SPOKEN: return SPOKEN[part].split()
    if part.endswith("'s") and known(part[:-2]): return [part[:-2]]  # possessive: close enough
    for k in range(2, len(part) - 1):  # compound of two known words, e.g. payslips
        if known(part[:k]) and known(part[k:]): return [part[:k], part[k:]]
    return []

def tokenize(words, base):
    tokens, owner = [], []
    for i, w in enumerate(words):
        for part in w.lower().replace('£', '').split('-'):
            part = part.strip("'")
            for t in spell(part):
                tokens.append(t); owner.append(base + i)
    return tokens, owner

def run(raw_bytes, tokens):
    d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL')
    d.set_align_text(' '.join(tokens))
    d.start_utt(); d.process_raw(raw_bytes, full_utt=True); d.end_utt()
    seg = d.seg()
    if seg is None: return None
    segs = [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in seg
            if s.word not in ('<s>', '</s>', '<sil>', '(NULL)') and not s.word.startswith('[')]
    return segs if len(segs) == len(tokens) else None

with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, 'a.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 's16le', raw], check=True)
    pcm = open(raw, 'rb').read()

tokens, owner = tokenize(orig, 0)
segs = run(pcm, tokens)
if segs is None:
    # fallback: cut the audio at its longest pauses, one piece per script line, align line by line
    lines = [l for l in text.splitlines() if l.strip()]
    sd = subprocess.run(['ffmpeg', '-i', audio, '-af', 'silencedetect=noise=-35dB:d=0.25', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', sd)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', sd)]
    gaps = [(e - s, (s + e) / 2) for s, e in zip(st, en) if s > 0.3 and e < len(pcm) / 32000 - 0.3]
    cuts = sorted(m for _, m in sorted(gaps, reverse=True)[:len(lines) - 1])
    if len(cuts) != len(lines) - 1:
        sys.exit('alignment failed: the recording does not match the script closely enough')
    bounds = [0.0] + cuts + [len(pcm) / 32000]
    segs, tokens, owner, base = [], [], [], 0
    for li, line in enumerate(lines):
        lw = re.findall(r"[A-Za-z0-9£%&']+(?:[-'][A-Za-z0-9]+)*", line)
        tk, ow = tokenize(lw, base); base += len(lw)
        a, b = bounds[li], bounds[li + 1]
        sg = run(pcm[int(a * 16000) * 2:int(b * 16000) * 2], tk)
        if sg is None:
            sys.exit(f'alignment failed on line {li + 1}: "{line[:60]}" doesn\'t match the recording')
        segs += [(s + a, e + a) for s, e in sg]; tokens += tk; owner += ow
    print('aligned line by line')

times = {}
for (s, e), i in zip(segs, owner):
    if i in times: times[i][1] = e
    else: times[i] = [s, e]
res = []
for i, w in enumerate(orig):
    if i in times:
        res.append({'w': w, 's': round(times[i][0], 2), 'e': round(times[i][1], 2)})
    else:
        res.append({'w': w, 's': None, 'e': None})
for i, r in enumerate(res):  # fill words that couldn't be aligned
    if r['s'] is None:
        prev = res[i - 1]['e'] if i else 0
        nxt = next((x['s'] for x in res[i + 1:] if x['s'] is not None), prev + 0.4)
        r['s'], r['e'] = round(prev, 2), round(max(nxt, prev + 0.2), 2)
json.dump(res, open(out, 'w'))
missing = [w for i, w in enumerate(orig) if i not in times]
print(f'{len(res)} words, speech ends at {res[-1]["e"]}s' + (f', estimated: {missing}' if missing else ''))

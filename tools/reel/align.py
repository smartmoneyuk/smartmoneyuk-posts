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
          'nhs': 'n h s', 'isa': 'eye sa', 'ppc': 'p p c', 'uk': 'u k', 'gov': 'gov', '75': 'seventy five', 'esa': 'e s a', 'gp': 'g p',
          'dwp': 'd w p', 'kdp': 'k d p', '2': 'two', '1': 'one', '4': 'four', '0': 'point', '18': 'eighteen', '30': 'thirty', '60': 'sixty', '80': 'eighty', '6': 'six', '9': 'nine', '99': 'ninety nine', '£14': 'fourteen', '£8': 'eight', '£3': 'three', '01': 'oh one', '£5': 'five', '98': 'ninety eight', '£16': 'sixteen', '£9': 'nine', '28': 'twenty eight', '91p': 'ninety one p', '£19': 'nineteen', '£2': 'two', '71': 'seventy one', '12': 'twelve', '14': 'fourteen', '22': 'twenty two',
          'mot': 'm o t', 'chilli': 'chili', '1991': 'nineteen ninety one', '2003': 'two thousand and three',
          'ghic': 'gick', '1257l': 'twelve fifty seven l', 'vinted': 'vin ted', 'ebay': 'e bay'}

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
    if part in SPOKEN and all(known(x) for x in SPOKEN[part].split()): return SPOKEN[part].split()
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
    sd = subprocess.run(['ffmpeg', '-i', audio, '-af', 'silencedetect=noise=-35dB:d=0.12', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', sd)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', sd)]
    total = len(pcm) / 32000
    gaps = [(e - s, (s + e) / 2) for s, e in zip(st, en) if s > 0.3 and e < total - 0.3]
    speech0 = en[0] if en and st and st[0] < 0.05 else 0.0
    speech1 = st[-1] if st and st[-1] > total - 3 else total
    n = len(lines)
    def by_length():
        return sorted(m for _, m in sorted(gaps, reverse=True)[:n - 1])
    def by_position():
        L = [len(l) for l in lines]; cum, out, used = 0, [], set()
        for k in range(n - 1):
            cum += L[k]; want = speech0 + (speech1 - speech0) * cum / sum(L)
            cand = [g for g in gaps if g[1] not in used and (not out or g[1] > out[-1])]
            if not cand: return []
            g = min(cand, key=lambda g: abs(g[1] - want) - 0.8 * g[0]); out.append(g[1]); used.add(g[1])
        return out
    rough = []
    def try_cuts(cuts, strict=True):
        if len(cuts) != n - 1: return None
        rough.clear()
        bounds = [0.0] + cuts + [total]
        S, T, O, base = [], [], [], 0
        for li, line in enumerate(lines):
            lw = re.findall(r"[A-Za-z0-9£%&']+(?:[-'][A-Za-z0-9]+)*", line)
            tk, ow = tokenize(lw, base); base += len(lw)
            a, b = bounds[li], bounds[li + 1]
            sg = run(pcm[int(a * 16000) * 2:int(b * 16000) * 2], tk)
            if sg is None:
                if strict: return li
                # spread this line's words over its stretch of audio, by length
                inner = [g for g in gaps if a < g[1] < b]
                a2 = a + 0.15; b2 = b - 0.15
                L = [len(x) + 2 for x in lw]; tot = sum(L); t = a2
                for x, ln in zip(lw, L):
                    d = (b2 - a2) * ln / tot
                    for _ in tokenize([x], 0)[0] or ['']:
                        pass
                    k = len(tokenize([x], 0)[0])
                    for j in range(k):
                        S.append((t + d * j / k, t + d * (j + 1) / k))
                    t += d
                T += tk; O += ow; rough.append(li + 1)
                continue
            S += [(s + a, e + a) for s, e in sg]; T += tk; O += ow
        return S, T, O
    def greedy():
        # walk through the lines in order; for each, try the pauses nearest its expected end
        rate = (speech1 - speech0) / sum(len(l) for l in lines)
        S, T, O, base, start = [], [], [], 0, 0.0
        rough.clear()
        for li, line in enumerate(lines):
            lw = re.findall(r"[A-Za-z0-9£%&']+(?:[-'][A-Za-z0-9]+)*", line)
            tk, ow = tokenize(lw, base); base += len(lw)
            want = max(start, speech0) + rate * len(line)
            if li == n - 1:
                cands = [total]
            else:
                later = [g[1] for g in gaps if g[1] > start + 0.5]
                cands = sorted(later, key=lambda m: abs(m - want))[:8] or [min(max(want, start + 1.0), total)]
            hit = None
            for end in cands:
                if end - start < 0.3: continue
                sg = run(pcm[int(start * 16000) * 2:int(end * 16000) * 2], tk)
                if sg is not None:
                    hit = (end, sg); break
            if hit:
                end, sg = hit
                S += [(x + start, y + start) for x, y in sg]
            else:
                end = cands[0]
                a2, b2 = start + 0.15, end - 0.15
                L = [len(x) + 2 for x in lw]; tot = sum(L); t = a2
                for x, ln in zip(lw, L):
                    d = (b2 - a2) * ln / tot; k = len(tokenize([x], 0)[0])
                    for j in range(k):
                        S.append((t + d * j / k, t + d * (j + 1) / k))
                    t += d
                rough.append(li + 1)
            T += tk; O += ow; start = end
        return S, T, O
    best = None
    for name, fn in (('length', lambda: try_cuts(by_length(), strict=False)),
                     ('position', lambda: try_cuts(by_position(), strict=False)),
                     ('greedy', greedy)):
        r = fn()
        if isinstance(r, tuple) and (best is None or len(rough) < len(best[1])):
            best = (r, list(rough))
        if best and not best[1]: break
    if best is None:
        sys.exit('alignment failed: the recording does not match the script closely enough')
    res1, rough_lines = best
    if rough_lines:
        print(f'WARNING: line(s) {rough_lines} did not match the recording exactly; their captions are timed roughly. Check those frames.')
    segs, tokens, owner = res1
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

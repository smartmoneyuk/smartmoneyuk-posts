#!/usr/bin/env python3
"""Silent 15s book/KDP tip reels (1080x1920, cream sticker style matching the owner's book reels).
The owner adds a trending sound herself when posting.

usage: python3 tools/bookreel/make_tip_reel.py <config.json> <node_modules> <out.mp4>
config: {"scenes": [ {"label": "...<b>accent</b>...", "sub": "...", "card": "big tip text"? , "num": "1"?, "img": "path.jpg"?}, ... ]}
5 scenes x 3s, 0.3s crossfades, gentle zoom. A scene shows "img" (a page/cover image) or "card" (a big tip card)."""
import base64, sys, os, json, asyncio, subprocess, tempfile

cfg_path, NM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(cfg_path)); REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def b64(p, mime): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
F = lambda w, fam: b64(f'{NM}/@fontsource/{fam}/files/{fam}-latin-{w}-normal.woff2', 'font/woff2')
CSS = f"""@font-face{{font-family:M;font-weight:800;src:url({F(800,'montserrat')})}}
@font-face{{font-family:P;font-weight:600;src:url({F(600,'poppins')})}}
@font-face{{font-family:P;font-weight:500;src:url({F(500,'poppins')})}}
*{{margin:0;box-sizing:border-box}} body{{width:1080px;height:1920px;overflow:hidden;background:#FBF3E4;
 background-image:radial-gradient(#e7c9b8 3px,transparent 4px),radial-gradient(#c9d7e6 3px,transparent 4px);background-size:90px 90px,130px 130px;background-position:0 0,45px 60px}}
.lab{{position:absolute;top:190px;left:50%;transform:translateX(-50%) rotate(-1.5deg);width:900px;text-align:center;background:#fff;border-radius:34px;padding:30px 40px;
 box-shadow:0 14px 34px rgba(30,27,60,.14);font:800 62px/1.15 M;color:#1E2A5A}} .lab b{{color:#E2725B}}
.sub{{position:absolute;bottom:200px;left:50%;transform:translateX(-50%);background:#1E2A5A;color:#FBF3E4;border-radius:40px;padding:22px 40px;font:600 38px P;white-space:nowrap}}
.pg{{position:absolute;left:50%;top:500px;transform:translateX(-50%) rotate(1.2deg);width:720px;border-radius:14px;box-shadow:0 30px 60px rgba(30,27,60,.28)}}
.card{{position:absolute;left:110px;right:110px;top:620px;min-height:640px;background:#fff;border-radius:40px;padding:70px 64px;box-shadow:0 30px 60px rgba(30,27,60,.16);
 transform:rotate(.8deg);display:flex;flex-direction:column;justify-content:center;font:600 54px/1.3 P;color:#1E2A5A}}
.card b{{color:#E2725B}} .num{{width:120px;height:120px;border-radius:50%;background:#E2725B;color:#fff;display:grid;place-items:center;font:800 64px M;margin-bottom:40px}}
.card small{{display:block;font:500 38px/1.4 P;color:#5B5146;margin-top:26px}}"""

async def frames(tmp):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        for i, s in enumerate(cfg['scenes'], 1):
            mid = ''
            if s.get('img'):
                ip = s['img'] if os.path.isabs(s['img']) else os.path.join(REPO, s['img'])
                mid = f'<img class="pg" src="{b64(ip, "image/jpeg")}">'
            elif s.get('card'):
                mid = '<div class="card">' + (f'<div class="num">{s["num"]}</div>' if s.get('num') else '') + '<div>' + s['card'] + '</div></div>'
            await pg.set_content(f'<html><style>{CSS}</style><body><div class="lab">{s["label"]}</div>{mid}<div class="sub">{s["sub"]}</div></body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'{tmp}/f{i}.png')
        await b.close()

tmp = tempfile.mkdtemp(); asyncio.run(frames(tmp)); n = len(cfg['scenes']); assert n == 5
inp = []; fc = ''
for i in range(1, 6):
    inp += ['-loop', '1', '-t', '3.3', '-i', f'{tmp}/f{i}.png']
    fc += f"[{i-1}:v]scale=1188:2112,zoompan=z='1+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=99:s=1080x1920:fps=30,setsar=1,format=yuv420p[v{i}];"
fc += ('[v1][v2]xfade=transition=fade:duration=0.3:offset=3.0[x1];[x1][v3]xfade=transition=fade:duration=0.3:offset=6.0[x2];'
       '[x2][v4]xfade=transition=fade:duration=0.3:offset=9.0[x3];[x3][v5]xfade=transition=fade:duration=0.3:offset=12.0,trim=duration=15[out]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '[out]', '-c:v', 'libx264', '-preset', 'veryfast',
                '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/f1.png', '-i', f'{tmp}/f2.png', '-i', f'{tmp}/f3.png', '-i', f'{tmp}/f4.png', '-i', f'{tmp}/f5.png',
                '-filter_complex', '[0]scale=216:-1[a];[1]scale=216:-1[b];[2]scale=216:-1[c];[3]scale=216:-1[d];[4]scale=216:-1[e];[a][b][c][d][e]hstack=5',
                OUT.replace('.mp4', '_contact.jpg')], check=True)
print('wrote', OUT)

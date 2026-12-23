#!/usr/bin/env python3
"""Smart Money UK carousel maker (v2 brand: deep navy, white, emerald, subtle gold). 1080x1350 JPEG slides.

usage: python3 tools/carousel/make.py carousels/<date>_<slug>/config.json <node_modules_dir>
  node_modules needs: @iconify-json/fluent-emoji-flat @fontsource/montserrat @fontsource/poppins
  (npm i in a build dir; same as the reel builder). Writes slideN.jpg next to config.json, plus contact.jpg.

config: {"slides": [ ... ]}, 2-10 slides. *stars* mark gold accent words. Slide types:
  cover  tag, title, sub?, icon?
  list   tag?, head, items[{"t": title, "s": sub?, "icon": name?}]  (max 5)
  steps  tag?, head, items[{"t": title, "s": sub?}]                  (numbered, max 5)
  stat   tag?, prefix?, value, suffix?, label, note?
  chips  tag?, head, chips[{"text", "kind": "eligible|everyone|depends|discount"}], note?
  book   tag?, head, image (repo path), text, price?               (book showcase, image on the left)
  cta    head, items["Save this", ...], link?
Any slide: "source": "gov.uk" (official source chip, text only, no logos).
Never use the money-bag or bank icons (they show a $ sign)."""
import json, sys, os, base64, re, asyncio

cfg_path, NM = sys.argv[1], sys.argv[2]
cfg = json.load(open(cfg_path)); out = os.path.dirname(os.path.abspath(cfg_path))
icons = json.load(open(f'{NM}/@iconify-json/fluent-emoji-flat/icons.json'))
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def icon(name):
    ic = icons['icons'][name]; w = ic.get('width', icons.get('width', 32)); h = ic.get('height', icons.get('height', 32))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
    return 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()
def font(p): return 'data:font/woff2;base64,' + base64.b64encode(open(f'{NM}/@fontsource/{p}', 'rb').read()).decode()
def em(t): return re.sub(r'\*(.+?)\*', r'<b class="g">\1</b>', t)
def img(path):
    p = path if os.path.isabs(path) else os.path.join(REPO, path)
    return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

KIND = {'eligible': ('ONLY IF ELIGIBLE', '#F2C14E', '#0B1B33'), 'everyone': ('FOR EVERYONE', '#1FB57A', '#0B1B33'),
        'depends': ('DEPENDS', '#C9D6E3', '#0B1B33'), 'discount': ('A DISCOUNT', '#FFFFFF', '#0B1B33')}

CSS = f"""
@font-face{{font-family:M;font-weight:800;src:url({font('montserrat/files/montserrat-latin-800-normal.woff2')})}}
@font-face{{font-family:M;font-weight:700;src:url({font('montserrat/files/montserrat-latin-700-normal.woff2')})}}
@font-face{{font-family:P;font-weight:400;src:url({font('poppins/files/poppins-latin-400-normal.woff2')})}}
@font-face{{font-family:P;font-weight:500;src:url({font('poppins/files/poppins-latin-500-normal.woff2')})}}
@font-face{{font-family:P;font-weight:600;src:url({font('poppins/files/poppins-latin-600-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;background:#0B1B33;color:#fff;font-family:P}}
.s{{position:relative;width:1080px;height:1350px;padding:150px 84px 150px;overflow:hidden;
  background:radial-gradient(700px 560px at 12% 18%,rgba(31,181,122,.32),transparent 70%),
             radial-gradient(620px 520px at 95% 92%,rgba(46,90,200,.30),transparent 70%),#0B1B33}}
.s:before{{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),
  linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:54px 54px}}
.top{{position:absolute;top:62px;left:84px;right:84px;display:flex;align-items:center;gap:16px;font:700 28px M;letter-spacing:2px}}
.mark{{width:52px;height:52px;border-radius:14px;background:#F2C14E;color:#0B1B33;display:grid;place-items:center;font:800 32px M}}
.top .n{{margin-left:auto;color:#9FB3C8;font:500 26px P;letter-spacing:0}}
.top .uk{{color:#F2C14E}}
.bot{{position:absolute;bottom:58px;left:84px;right:84px;display:flex;align-items:center;font:600 28px P;color:#1FB57A}}
.bot .sw{{margin-left:auto;color:#fff}}
.src{{position:absolute;bottom:120px;left:84px;display:inline-flex;gap:10px;align-items:center;padding:10px 20px;border-radius:40px;
  background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.15);font:500 24px P;color:#C9D6E3}}
.tag{{display:inline-block;padding:10px 22px;border-radius:40px;background:#F2C14E;color:#0B1B33;font:800 24px M;letter-spacing:2px;margin-bottom:34px}}
h1{{font:800 104px/1.04 M;text-transform:uppercase;letter-spacing:-1px}}
h2{{font:800 66px/1.08 M;text-transform:uppercase;margin-bottom:44px}}
.g{{color:#1FB57A;font-weight:inherit}}
.sub{{font:500 40px/1.4 P;color:#C9D6E3;margin-top:36px}}
.ic{{position:absolute;right:84px;bottom:170px;width:320px;height:320px;filter:drop-shadow(0 20px 40px rgba(0,0,0,.4))}}
.row{{display:flex;gap:28px;align-items:center;padding:28px 32px;margin-bottom:22px;border-radius:28px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.12)}}
.row img{{width:68px;height:68px;flex:none}}
.num{{width:68px;height:68px;flex:none;border-radius:50%;background:#1FB57A;color:#0B1B33;display:grid;place-items:center;font:800 34px M}}
.row .t{{font:600 38px/1.25 P}} .row .d{{font:400 29px/1.35 P;color:#C9D6E3;margin-top:4px}}
.big{{font:800 230px/1 M;color:#1FB57A;margin:20px 0 30px;letter-spacing:-4px}}
.lab{{font:600 50px/1.25 P}} .note{{font:400 32px/1.45 P;color:#C9D6E3;margin-top:30px}}
.chip{{display:flex;align-items:center;gap:24px;padding:30px 32px;margin-bottom:22px;border-radius:28px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.12);font:600 38px/1.25 P}}
.chip span{{flex:1}} .chip i{{font:800 22px M;font-style:normal;padding:10px 16px;border-radius:30px;white-space:nowrap;letter-spacing:1px}}
.bk{{display:flex;gap:44px;align-items:center}} .bk img{{width:500px;border-radius:24px;box-shadow:0 30px 60px rgba(0,0,0,.45);flex:none}}
.bk .t{{font:400 34px/1.45 P;color:#E3EAF2}} .price{{display:inline-block;margin-top:30px;padding:12px 26px;border-radius:40px;border:2px solid #F2C14E;color:#F2C14E;font:700 30px M}}
.c{{position:absolute;left:84px;right:84px;top:150px;bottom:180px;display:flex;flex-direction:column;justify-content:center}}
.c.top0{{justify-content:flex-start;padding-top:60px}} .c>*{{flex:none}} .tag{{align-self:flex-start}}
.link{{margin-top:40px;padding:26px 32px;border-radius:28px;background:#fff;color:#0B1B33;font:700 36px M;text-align:center}}
"""

def slide(s, n, T):
    k = s['type']; h = ''
    tag = f'<div class="tag">{s["tag"]}</div>' if s.get('tag') else ''
    if k == 'cover':
        h = f'{tag}<h1>{em(s["title"])}</h1>' + (f'<div class="sub">{em(s["sub"])}</div>' if s.get('sub') else '')
    elif k in ('list', 'steps'):
        h = f'{tag}<h2>{em(s["head"])}</h2>'
        for j, it in enumerate(s['items']):
            lead = f'<img src="{icon(it.get("icon", "check-mark-button"))}">' if k == 'list' else f'<div class="num">{j + 1}</div>'
            h += f'<div class="row">{lead}<div><div class="t">{em(it["t"])}</div>' + (f'<div class="d">{em(it["s"])}</div>' if it.get('s') else '') + '</div></div>'
    elif k == 'stat':
        h = f'{tag}<div class="big">{s.get("prefix", "")}{s["value"]}{s.get("suffix", "")}</div><div class="lab">{em(s["label"])}</div>' + (f'<div class="note">{em(s["note"])}</div>' if s.get('note') else '')
    elif k == 'chips':
        h = f'{tag}<h2>{em(s["head"])}</h2>'
        for c in s['chips']:
            kk = KIND[c.get('kind', 'eligible')]
            h += f'<div class="chip"><span>{em(c["text"])}</span><i style="background:{kk[1]};color:{kk[2]}">{kk[0]}</i></div>'
        if s.get('note'): h += f'<div class="note">{em(s["note"])}</div>'
    elif k == 'book':
        h = f'{tag}<h2>{em(s["head"])}</h2><div class="bk"><img src="{img(s["image"])}"><div><div class="t">{em(s["text"])}</div>' + (f'<div class="price">{s["price"]}</div>' if s.get('price') else '') + '</div></div>'
    elif k == 'cta':
        h = f'<h2>{em(s["head"])}</h2>' + ''.join(f'<div class="row"><div class="num">{j + 1}</div><div class="t">{em(t)}</div></div>' for j, t in enumerate(s['items']))
        if s.get('link'): h += f'<div class="link">{s["link"]}</div>'
    src = f'<div class="src">Source: {s["source"]}</div>' if s.get('source') else ''
    sw = '<span class="sw">Swipe →</span>' if n < T else ''
    ic = f'<img class="ic" src="{icon(s["icon"])}">' if k == 'cover' and s.get('icon') else ''
    return (f'<div class="s {"cov" if k == "cover" else ""}"><div class="top"><div class="mark">£</div>SMART MONEY <span class="uk">UK</span>'
            f'<span class="n">{n}/{T}</span></div><div class="c{" top0" if k == "cover" else ""}">{h}</div>{ic}{src}'
            f'<div class="bot">@smartmoneyuk_{sw}</div></div>')

async def main():
    from playwright.async_api import async_playwright
    S = cfg['slides']; T = len(S); assert 2 <= T <= 10
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, s in enumerate(S, 1):
            await pg.set_content(f'<html><head><style>{CSS}</style></head><body>{slide(s, i, T)}</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(150)
            over = await pg.evaluate('''() => { const s=document.querySelector('.s'), r=s.getBoundingClientRect();
              const bad=[...s.querySelectorAll('h1,h2,.row,.chip,.note,.lab,.big,.bk,.link,.sub')].filter(e=>e.getBoundingClientRect().bottom>r.bottom-150);
              return bad.map(e=>e.className||e.tagName) }''')
            if over: print(f'WARNING slide {i}: content runs into the footer: {over}')
            await pg.screenshot(path=f'{out}/slide{i}.jpg', type='jpeg', quality=92)
        await b.close()
    from PIL import Image
    ims = [Image.open(f'{out}/slide{i}.jpg').resize((270, 338)) for i in range(1, T + 1)]
    sheet = Image.new('RGB', (270 * min(T, 5), 338 * ((T + 4) // 5)), 'white')
    for j, im in enumerate(ims): sheet.paste(im, ((j % 5) * 270, (j // 5) * 338))
    sheet.save(f'{out}/contact.jpg', quality=85)
    print(f'wrote {T} slides + contact.jpg in {out}')

asyncio.run(main())

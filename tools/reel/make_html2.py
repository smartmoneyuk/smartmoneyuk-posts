#!/usr/bin/env python3
"""Smart Money UK premium reel page (v2 brand: deep navy, white, emerald, gold).
usage: make_html2.py config.json words.json node_modules_dir out.html [cover.html]

Scenes are timed by spoken phrases, so they survive audio cleanup:
  {"at": "these are royal mail's", "type": "...", ...}   (first scene: "at": 0)
Scene types and their fields:
  hook      tag, lines[[word, word*accent], ...] (accent words wrapped in *stars*), icon
  card      tag?, head, sub?, icon, side?[icon, icon], badge?   (illustration card)
  any scene can add "footage": "broll/<clip>.webm" (+ "clip_start" secs) to play her real footage behind it
  (prepare clips with tools/reel/prep_broll.sh); a card with footage and no icon is a full-screen footage shot
  stat      tag?, prefix?, value (number), suffix?, label, icon?   (animated counter)
  list      tag?, head, items[{"at": phrase, "text": "...", "icon": "..."}]   (progressive checklist)
  timeline  tag?, head, items[{"at": phrase, "date": "Fri 18 Dec", "text": "2nd Class", "accent": bool}]
  compare   tag?, left{label, value, note}, right{label, value, note}, at_right: phrase
  eligibility  head, chips[{"text":..., "kind": "eligible|everyone|depends|discount"}], note?
  source    head, sources["royalmail.com", ...], note?   (official source chip, text only, no logos)
  cta       head, items["Save", "Share", "Follow"]
Config top level: title (cover), cover_sub, accent ("emerald"|"gold"), keywords [phrases to highlight in captions],
duration, scenes[]. Icons are names from @iconify-json/fluent-emoji-flat."""
import json, sys, base64, re

cfg = json.load(open(sys.argv[1])); words = json.load(open(sys.argv[2]))
NM = sys.argv[3]; out = sys.argv[4]; cover_out = sys.argv[5] if len(sys.argv) > 5 else None
icons = json.load(open(f'{NM}/@iconify-json/fluent-emoji-flat/icons.json'))

def icon(name):
    ic = icons['icons'][name]
    w = ic.get('width', icons.get('width', 32)); h = ic.get('height', icons.get('height', 32))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
    return 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()

def font(path):
    return 'data:font/woff2;base64,' + base64.b64encode(open(f'{NM}/@fontsource/{path}', 'rb').read()).decode()

def norm(w): return re.sub(r"[^a-z0-9£%&']", '', w.lower())
W = [norm(w['w']) for w in words]
cursor = [0]
def when(phrase, floor=0):
    """time of the first word of `phrase`, searching forward from the last match"""
    if isinstance(phrase, (int, float)): return float(phrase)
    toks = [norm(x) for x in phrase.split()]
    for start in (cursor[0], 0):
        for i in range(start, len(W) - len(toks) + 1):
            if W[i:i + len(toks)] == toks and words[i]['s'] >= floor - 0.01:
                cursor[0] = i + 1
                return words[i]['s']
    sys.exit(f'phrase not found in recording: "{phrase}"')

# resolve times + icons
for sc in cfg['scenes']:
    sc['t'] = max(0.0, when(sc['at']) - 0.12) if sc['at'] != 0 else 0.0
    for k in ('icon',):
        if sc.get(k): sc[k + '_src'] = icon(sc[k])
    if sc.get('side'): sc['side_src'] = [icon(x) for x in sc['side']]
    if sc.get('footage'):
        import os
        fp = os.path.abspath(sc['footage'])
        if not os.path.exists(fp): sys.exit(f'footage not found: {fp}')
        sc['footage_src'] = 'file://' + fp
    for it in sc.get('items', []) if isinstance(sc.get('items'), list) else []:
        if isinstance(it, dict):
            if it.get('at') is not None: it['t'] = when(it['at']) - 0.05
            if it.get('icon'): it['icon_src'] = icon(it['icon'])
    if sc.get('at_right'): sc['t_right'] = when(sc['at_right']) - 0.05
    for c in sc.get('chips', []):
        if c.get('at'): c['t'] = when(c['at']) - 0.05

# caption_fix: [{"from": "spoken phrase", "to": "£4.65"}] shows the corrected text in the captions (every
# occurrence, highlighted) when the recording says something now outdated. Scene timing above uses the spoken words.
fixed = []
for f in cfg.get('caption_fix', []):
    toks = [norm(x) for x in f['from'].split()]; n = len(toks); i = 0; out_w = []
    Wc = [norm(w['w']) for w in words]
    while i < len(words):
        if Wc[i:i + n] == toks:
            out_w.append({'w': f['to'] + (words[i + n - 1]['w'][-1] if words[i + n - 1]['w'][-1:] in '.,?!:;' else ''),
                          's': words[i]['s'], 'e': words[i + n - 1]['e'], 'fix': True}); i += n
        else:
            out_w.append(words[i]); i += 1
    words = out_w
W = [norm(w['w']) for w in words]

# caption chunks (2-3 words, break on punctuation/pauses) with keyword marking
kw = [[norm(x) for x in k.split()] for k in cfg.get('keywords', [])]
mark = [bool(w.get('fix')) for w in words]
for k in kw:
    for i in range(len(W) - len(k) + 1):
        if W[i:i + len(k)] == k:
            for j in range(i, i + len(k)): mark[j] = True
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append({'w': w['w'].strip('.,?!:;"').upper(), 's': w['s'], 'e': w['e'], 'k': mark[i]})
    nxt = words[i + 1] if i + 1 < len(words) else None
    if (len(cur) >= 3 or w['w'][-1:] in '.,?!:;' or nxt is None or nxt['s'] - w['e'] > 0.22
            or len(' '.join(x['w'] for x in cur)) > 15):
        chunks.append(cur); cur = []

ui = {k: icon(v) for k, v in {'save': 'bookmark', 'share': 'envelope-with-arrow', 'follow': 'bell',
      'check': 'check-mark-button', 'pin': 'round-pushpin', 'search': 'magnifying-glass-tilted-left',
      'shield': 'shield', 'coin': 'coin'}.items()}
C = dict(cfg); C['chunks'] = chunks; C['ui'] = ui
ACC = '#10B981' if cfg.get('accent', 'emerald') == 'emerald' else '#F5C542'

CSS = f'''
@font-face{{font-family:M;font-weight:700;src:url({font('montserrat/files/montserrat-latin-700-normal.woff2')})}}
@font-face{{font-family:M;font-weight:800;src:url({font('montserrat/files/montserrat-latin-800-normal.woff2')})}}
@font-face{{font-family:M;font-weight:900;src:url({font('montserrat/files/montserrat-latin-900-normal.woff2')})}}
@font-face{{font-family:P;font-weight:500;src:url({font('poppins/files/poppins-latin-500-normal.woff2')})}}
@font-face{{font-family:P;font-weight:600;src:url({font('poppins/files/poppins-latin-600-normal.woff2')})}}
:root{{--navy:#0B1F3A;--navy2:#071427;--ink:#fff;--em:#10B981;--gold:#F5C542;--acc:{ACC};--soft:rgba(255,255,255,.72)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:var(--navy2)}}
body{{color:var(--ink);font-family:P;position:relative}}
#bg{{position:absolute;inset:-60px;background:radial-gradient(1200px 900px at 50% 30%,#12305a 0%,var(--navy) 45%,var(--navy2) 100%)}}
#grid{{position:absolute;inset:-200px;background-image:linear-gradient(rgba(255,255,255,.045) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.045) 2px,transparent 2px);background-size:90px 90px}}
.glow{{position:absolute;border-radius:50%;filter:blur(90px);opacity:.55}}
#stage{{position:absolute;inset:0}}
#bars{{position:absolute;left:60px;right:60px;top:56px;display:flex;gap:12px;z-index:5}}
.bar{{flex:1;height:7px;border-radius:4px;background:rgba(255,255,255,.18);overflow:hidden}}
.bar i{{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--em),var(--gold))}}
#brand{{position:absolute;left:60px;top:100px;display:flex;align-items:center;gap:14px;font:800 30px M;letter-spacing:3px;z-index:5}}
#brand .c{{width:48px;height:48px;border-radius:14px;background:linear-gradient(135deg,var(--gold),#d9a520);color:var(--navy);display:flex;align-items:center;justify-content:center;font:900 30px M;letter-spacing:0}}
#brand span{{color:var(--gold)}}
.scene{{position:absolute;inset:0;opacity:0;will-change:transform,opacity}}
.tag{{position:absolute;left:60px;top:200px;padding:12px 24px;border-radius:40px;font:800 30px M;letter-spacing:2px;color:var(--navy);background:var(--gold)}}
.tag.em{{background:var(--em);color:#fff}}
.h{{position:absolute;left:60px;right:60px;font:900 88px/1.02 M;text-transform:uppercase;letter-spacing:-1px}}
.h em,.hk em{{font-style:normal;color:var(--acc)}}
.lbl em,.chip em,.li em{{font-style:normal;color:var(--gold)}}
.sub{{position:absolute;left:62px;right:60px;font:500 44px/1.3 P;color:var(--soft)}}
.card{{position:absolute;left:90px;right:90px;border-radius:44px;background:linear-gradient(160deg,rgba(255,255,255,.12),rgba(255,255,255,.04));border:2px solid rgba(255,255,255,.14);box-shadow:0 40px 80px rgba(0,0,0,.35)}}
.ill{{position:absolute;left:50%;width:520px;height:520px;margin-left:-260px}}
.halo{{position:absolute;left:50%;width:640px;height:640px;margin-left:-320px;border-radius:50%;background:radial-gradient(circle,rgba(16,185,129,.35),rgba(16,185,129,0) 65%)}}
.side{{position:absolute;width:170px;height:170px}}
.badge{{position:absolute;left:60px;width:110px;height:110px;border-radius:30px;background:var(--acc);color:#fff;font:900 70px M;display:flex;align-items:center;justify-content:center}}
.hk{{position:absolute;left:60px;right:60px;top:300px;font:900 124px/1.0 M;text-transform:uppercase;letter-spacing:-2px}}
.hk .w{{display:inline-block;margin-right:26px}}
.num{{position:absolute;left:0;right:0;text-align:center;font:900 260px/1 M;color:var(--gold);letter-spacing:-6px}}
.lbl{{position:absolute;left:80px;right:80px;text-align:center;font:700 54px/1.2 M;text-transform:uppercase}}
.li{{position:absolute;left:90px;right:90px;height:150px;border-radius:32px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.12);display:flex;align-items:center;gap:30px;padding:0 34px;font:800 50px/1.1 M}}
.li img{{width:86px;height:86px;flex:none}}
.li.on{{background:linear-gradient(90deg,rgba(16,185,129,.28),rgba(16,185,129,.08));border-color:var(--em)}}
.tl{{position:absolute;left:150px;width:6px;background:rgba(255,255,255,.18);border-radius:3px}}
.tlfill{{position:absolute;left:150px;width:6px;background:linear-gradient(var(--em),var(--gold));border-radius:3px}}
.ti{{position:absolute;left:120px;right:70px;height:190px}}
.ti .dot{{position:absolute;left:12px;top:56px;width:54px;height:54px;border-radius:50%;background:var(--navy);border:6px solid var(--em)}}
.ti.acc .dot{{border-color:var(--gold);background:var(--gold)}}
.ti .d{{position:absolute;left:110px;top:20px;font:900 76px/1 M;text-transform:uppercase}}
.ti.acc .d{{color:var(--gold)}}
.ti .x{{position:absolute;left:112px;top:108px;font:600 44px P;color:var(--soft)}}
.cmp{{position:absolute;top:640px;width:430px;height:560px;border-radius:40px;padding:44px 36px;text-align:center}}
.cmp .k{{font:800 40px M;text-transform:uppercase;letter-spacing:1px}}
.cmp .v{{font:900 130px/1.1 M;margin-top:40px}}
.cmp .n{{font:500 38px/1.3 P;color:var(--soft);margin-top:24px}}
.chip{{position:absolute;left:90px;right:90px;height:140px;border-radius:70px;display:flex;align-items:center;padding:0 44px;gap:28px;font:800 46px M}}
.chip i{{font-style:normal;font:900 30px M;padding:10px 18px;border-radius:20px;letter-spacing:1px}}
.src{{position:absolute;left:90px;right:90px;height:150px;border-radius:30px;background:#fff;color:var(--navy);display:flex;align-items:center;gap:30px;padding:0 40px;font:800 54px M}}
.src img{{width:80px;height:80px}}
#cap{{position:absolute;left:50px;right:50px;top:1500px;text-align:center;font:900 92px/1.08 M;color:#fff;text-transform:uppercase;z-index:6;
 -webkit-text-stroke:12px var(--navy2);paint-order:stroke fill;letter-spacing:-1px}}
#cap .k{{color:var(--gold)}}
#cap .on{{color:var(--em)}}
#cap .k.on{{color:var(--gold);text-decoration:underline;text-decoration-thickness:10px;text-underline-offset:14px;text-decoration-color:var(--em)}}
#handle{{position:absolute;right:60px;top:110px;font:700 30px M;color:var(--soft);z-index:5}}
'''

JS = r'''
const S=C.scenes, N=S.length, $=s=>document.querySelector(s);
const ease=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const back=x=>{x=Math.max(0,Math.min(1,x));const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const fmt=(v,dec)=>dec?v.toFixed(dec):Math.round(v).toLocaleString('en-GB');
function el(tag,cls,html,css){const d=document.createElement(tag);if(cls)d.className=cls;if(html!=null)d.innerHTML=html;if(css)d.style.cssText=css;return d}
const em=s=>s.replace(/\*(.+?)\*/g,'<em>$1</em>');
const stage=$('#stage'), bars=$('#bars');
S.forEach((s,i)=>{
 bars.appendChild(el('div','bar','<i></i>'));
 const d=el('div','scene'); d.id='s'+i; stage.appendChild(d); s.el=d;
 if(s.footage_src){const v=el('video','fv',null,'position:absolute;inset:0;width:100%;height:100%;object-fit:cover');v.muted=true;v.preload='auto';v.src=s.footage_src;d.appendChild(v);s.vid=v;
   d.appendChild(el('div',null,null,'position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,20,39,.82) 0%,rgba(7,20,39,.35) 38%,rgba(7,20,39,.35) 62%,rgba(7,20,39,.9) 100%)'));}
 if(s.tag) d.appendChild(el('div','tag'+(s.tag_em?' em':''),s.tag));
 const top=s.tag?300:220;
 if(s.type==='hook'){
   const hk=el('div','hk'); s.ws=[];
   s.lines.forEach(line=>{line.split(' ').forEach(w=>{const sp=el('span','w',em(w));hk.appendChild(sp);s.ws.push(sp)});hk.appendChild(el('br'))});
   d.appendChild(hk);
   if(s.icon_src){d.appendChild(el('div','halo',null,'top:900px'));d.appendChild(el('img','ill main',null,'top:960px'));d.lastChild.src=s.icon_src;}
 } else if(s.type==='card'){
   if(s.badge){d.appendChild(el('div','badge',s.badge,`top:${top}px`));}
   const h=el('div','h',em(s.head),`top:${s.badge?top+140:top}px`); d.appendChild(h); s.h=h;
   if(s.sub){s.sb=el('div','sub',s.sub);d.appendChild(s.sb)}
   if(s.icon_src){d.appendChild(el('div','halo',null,'top:760px'));
   const im=el('img','ill main',null,'top:820px');im.src=s.icon_src;d.appendChild(im);}
   (s.side_src||[]).forEach((src,j)=>{const x=el('img','side',null,j?'left:800px;top:1180px':'left:110px;top:800px');x.src=src;d.appendChild(x)});
 } else if(s.type==='stat'){
   const h=el('div','lbl',em(s.label),'top:1180px');d.appendChild(h);
   s.n=el('div','num','', 'top:820px');d.appendChild(s.n);
   if(s.icon_src){const im=el('img','ill main',null,'top:300px;width:420px;height:420px;margin-left:-210px');im.src=s.icon_src;d.appendChild(im)}
 } else if(s.type==='list'){
   d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   s.lis=s.items.map((it,j)=>{const li=el('div','li',`<img src="${it.icon_src||C.ui.check}"><span>${em(it.text)}</span>`,`top:${(s.list_top||560)+j*178}px`);d.appendChild(li);return li});
 } else if(s.type==='timeline'){
   d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   const y0=s.list_top||620, step=250, n=s.items.length;
   d.appendChild(el('div','tl',null,`top:${y0+80}px;height:${(n-1)*step}px`));
   s.fill=el('div','tlfill',null,`top:${y0+80}px;height:0px`);d.appendChild(s.fill);s.span=(n-1)*step;
   s.tis=s.items.map((it,j)=>{const ti=el('div','ti'+(it.accent?' acc':''),`<div class="dot"></div><div class="d">${it.date}</div><div class="x">${it.text}</div>`,`top:${y0+j*step}px`);d.appendChild(ti);return ti});
 } else if(s.type==='compare'){
   const L=s.left,R=s.right;
   s.l=el('div','cmp',`<div class="k">${L.label}</div><div class="v" style="${L.value.length>6?'font-size:84px':L.value.length>5?'font-size:104px':''}">${L.value}</div><div class="n">${L.note||''}</div>`,'left:70px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.14)');
   s.r=el('div','cmp',`<div class="k">${R.label}</div><div class="v" style="color:var(--gold);${R.value.length>6?'font-size:84px':R.value.length>5?'font-size:104px':''}">${R.value}</div><div class="n">${R.note||''}</div>`,'left:580px;background:linear-gradient(160deg,rgba(16,185,129,.35),rgba(16,185,129,.1));border:2px solid var(--em)');
   if(s.head)d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   d.appendChild(s.l);d.appendChild(s.r);
 } else if(s.type==='eligibility'){
   d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   const K={eligible:['ONLY IF ELIGIBLE','var(--gold)','var(--navy)'],everyone:['FOR EVERYONE','var(--em)','#fff'],depends:['DEPENDS ON YOU','#fff','var(--navy)'],discount:['DISCOUNT, NOT FREE','#fff','var(--navy)']};
   s.cs=s.chips.map((c,j)=>{const k=K[c.kind||'eligible'];const ch=el('div','chip',`<span style="flex:1">${em(c.text)}</span>${c.kind?`<i style="background:${k[1]};color:${k[2]}">${k[0]}</i>`:''}`,`top:${(s.list_top||600)+j*170}px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.14)`);d.appendChild(ch);return ch});
   if(s.note)d.appendChild(el('div','sub',s.note,`top:${(s.list_top||600)+s.chips.length*170+30}px`));
 } else if(s.type==='source'){
   d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   s.ss=s.sources.map((x,j)=>{const b=el('div','src',`<img src="${C.ui.search}"><span>${x}</span>`,`top:${(s.list_top||650)+j*190}px`);d.appendChild(b);return b});
   if(s.note){s.nt=el('div','sub',s.note,`top:${(s.list_top||650)+s.sources.length*190+30}px`);d.appendChild(s.nt)}
 } else if(s.type==='cta'){
   d.appendChild(el('div','h',em(s.head),`top:${top}px`));
   const map={Save:C.ui.save,Share:C.ui.share,Follow:C.ui.follow};
   s.cs=s.items.map((x,j)=>{const b=el('div','li',`<img src="${map[x.split(' ')[0]]||C.ui.check}"><span>${em(x)}</span>`,`top:${620+j*190}px`);d.appendChild(b);return b});
 }
});
let laid=false;
window.layout=function(){document.querySelectorAll('.hk').forEach(h=>{let fs=124;h.style.fontSize=fs+'px';while(h.scrollWidth>h.clientWidth+2&&fs>70){fs-=4;h.style.fontSize=fs+'px'}});S.forEach(s=>{if(s.h&&s.sb){s.sb.style.top=(s.h.offsetTop+s.h.offsetHeight+24)+'px'}
 s.el.querySelectorAll('.h').forEach(h=>{let fs=88;h.style.fontSize=fs+'px';while(h.offsetHeight>2*fs*1.04+4&&fs>60){fs-=4;h.style.fontSize=fs+'px'}});
 if(s.h&&s.sb){s.sb.style.top=(s.h.offsetTop+s.h.offsetHeight+24)+'px'}});laid=true};
function cam(t){ // slow drift of the background
 $('#grid').style.transform=`translate(${(t*12)%90}px,${(t*7)%90}px)`;
 $('#g1').style.transform=`translate(${Math.sin(t*.4)*120}px,${Math.cos(t*.3)*90}px)`;
 $('#g2').style.transform=`translate(${Math.cos(t*.35)*140}px,${Math.sin(t*.45)*110}px)`;
}
window.setT=function(t){
 if(!laid&&document.fonts.status==='loaded')layout();
 cam(t);
 let cur=0;S.forEach((s,i)=>{if(t>=s.t)cur=i});
 S.forEach((s,i)=>{
  const end=i+1<N?S[i+1].t:C.duration, d=s.el;
  bars.children[i].firstChild.style.width=(t>=end?100:t>=s.t?(t-s.t)/(end-s.t)*100:0)+'%';
  const vis = i===cur || (i===cur-1 && t-S[cur].t<0.3);
  if(!vis){d.style.opacity=0;return}
  const k=t-s.t, out=i<cur?ease((t-S[cur].t)/0.3):0;
  const inn=ease(k/0.35), z=1.0+0.035*Math.min(1,k/Math.max(2,end-s.t)); // slow push-in
  d.style.opacity=(i<cur?1-out:inn);
  d.style.transform=`translateX(${i<cur?-out*140:(1-inn)*140}px) scale(${i<cur?z+out*0.04:z})`;
  d.querySelectorAll('.tag').forEach(n=>{const a=back((k-0.05)/0.4);n.style.transform=`scale(${a})`;n.style.transformOrigin='left center'});
  const main=d.querySelector('.main'); if(main){const a=back((k-0.1)/0.5);main.style.transform=`translateY(${Math.sin(t*2)*12}px) scale(${0.7+0.3*a}) rotate(${Math.sin(t*1.3)*3}deg)`;main.style.opacity=ease((k-0.1)/0.25)}
  d.querySelectorAll('.side').forEach((n,j)=>{const a=back((k-0.3-j*0.12)/0.45);n.style.opacity=ease((k-0.3-j*0.12)/0.2);n.style.transform=`scale(${a}) translateY(${Math.sin(t*2+j*2)*16}px) rotate(${(j?1:-1)*10+Math.sin(t*1.5+j)*6}deg)`});
  d.querySelectorAll('.h,.sub,.badge,.lbl').forEach((n,j)=>{if(n.classList.contains('lbl'))return;const a=ease((k-0.05-j*0.08)/0.4);n.style.opacity=a;n.style.transform=`translateY(${(1-a)*50}px)`});
  if(s.type==='hook'){s.ws.forEach((w,j)=>{const a=back((k-j*0.12)/0.35);w.style.opacity=ease((k-j*0.12)/0.15);w.style.transform=`translateY(${(1-a)*60}px) scale(${0.8+0.2*a})`})}
  if(s.type==='stat'){const p=ease((k-0.2)/(s.count_secs||1.2));s.n.textContent=(s.prefix||'')+fmt(s.value*p,s.dec||0)+(s.suffix||'');s.n.style.transform=`scale(${0.85+0.15*back((k-0.1)/0.4)})`;const l=d.querySelector('.lbl');const a=ease((k-0.6)/0.4);l.style.opacity=a;l.style.transform=`translateY(${(1-a)*40}px)`}
  if(s.type==='list'){s.lis.forEach((li,j)=>{const tt=s.items[j].t??(s.t+0.3+j*0.5);const a=back((t-tt)/0.4);li.style.opacity=ease((t-tt)/0.2);li.style.transform=`translateX(${(1-a)*-120}px)`;li.classList.toggle('on',t>=tt&&(j+1>=s.lis.length||t<(s.items[j+1].t??1e9)))})}
  if(s.type==='timeline'){let last=-1;s.tis.forEach((ti,j)=>{const tt=s.items[j].t??(s.t+0.3+j*0.6);const a=back((t-tt)/0.4);ti.style.opacity=ease((t-tt)/0.2);ti.style.transform=`translateX(${(1-a)*80}px)`;if(t>=tt)last=j});
    const prev=Math.max(0,last), nt=s.items[prev].t??s.t; s.fill.style.height=(s.tis.length>1?Math.min(s.span,(prev*250)):0)+'px'}
  if(s.type==='compare'){const a=back((k-0.1)/0.45);s.l.style.opacity=ease((k-0.1)/0.2);s.l.style.transform=`translateY(${(1-a)*80}px)`;const tr=s.t_right??(s.t+0.8);const b=back((t-tr)/0.45);s.r.style.opacity=ease((t-tr)/0.2);s.r.style.transform=`translateY(${(1-b)*80}px) scale(${1+0.04*Math.sin(Math.max(0,t-tr)*3)*Math.exp(-Math.max(0,t-tr))})`}
  if(s.type==='eligibility'||s.type==='cta'){s.cs.forEach((c,j)=>{const tt=(s.chips&&s.chips[j].t)||(s.t+0.35+j*0.35);const a=back((t-tt)/0.4);c.style.opacity=ease((t-tt)/0.2);c.style.transform=`scale(${0.85+0.15*a})`})}
  if(s.type==='source'){s.ss.forEach((c,j)=>{const a=back((k-0.3-j*0.3)/0.4);c.style.opacity=ease((k-0.3-j*0.3)/0.2);c.style.transform=`translateY(${(1-a)*60}px)`})}
 });
 // captions
 const cap=$('#cap');let html='';
 for(const ch of C.chunks){const st=ch[0].s,en=ch[ch.length-1].e+0.18;
  if(t>=st-0.04&&t<en){let on=-1;ch.forEach((w,j)=>{if(t>=w.s-0.03)on=j});
   html=ch.map((w,j)=>`<span class="${w.k?'k ':''}${j===on?'on':''}">${w.w}</span>`).join(' ');
   cap.style.transform=`scale(${0.88+0.12*back((t-st)/0.16)})`;break}}
 cap.innerHTML=html;
 const waits=[];S.forEach(s=>{if(!s.vid)return;const on=parseFloat(s.el.style.opacity||0)>0;if(!on)return;
   const dur=s.vid.duration||10, want=((s.clip_start||0)+Math.max(0,t-s.t))%Math.max(0.5,dur-0.05);
   if(Math.abs(s.vid.currentTime-want)>0.001){waits.push(new Promise(r=>{const f=()=>{s.vid.removeEventListener('seeked',f);requestAnimationFrame(()=>r())};s.vid.addEventListener('seeked',f);setTimeout(r,1500)}));s.vid.currentTime=want}});
 return Promise.all(waits);
};
setT(0);
'''

def page(body_extra='', script=True):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="bg"></div><div id="grid"></div>
<div class="glow" id="g1" style="left:-200px;top:200px;width:700px;height:700px;background:#10B981"></div>
<div class="glow" id="g2" style="left:600px;top:1200px;width:640px;height:640px;background:#1d4ed8;opacity:.35"></div>
<div id="bars"></div><div id="brand"><div class="c">£</div>SMART MONEY <span>UK</span></div>
<div id="stage"></div><div id="cap"></div>{body_extra}
{"<script>const C="+json.dumps(C)+";"+JS+"</script>" if script else ""}</body></html>'''

open(out, 'w').write(page())
print('wrote', out)
if cover_out:
    cv = icon(cfg.get('cover_icon') or cfg['scenes'][0].get('icon') or 'coin')
    title = re.sub(r"\*(.+?)\*", r'<span style="color:#F5C542">\1</span>', cfg['title'])
    longest = max(len(w) for w in re.sub(r"[*]", "", cfg['title']).split())
    fs = int(min(150, 940 / (longest * 0.72)))
    extra = f'''<style>#bars,#cap{{display:none}}</style>
<div style="position:absolute;left:70px;right:70px;top:300px;bottom:120px;display:flex;flex-direction:column">
 <div><div class="tag" style="position:static;display:inline-block">{cfg.get('cover_tag','MONEY-SAVING TIP')}</div></div>
 <div style="font:900 {fs}px/0.98 M;text-transform:uppercase;letter-spacing:-3px;margin-top:40px">{title}</div>
 <div style="font:600 52px/1.3 P;color:rgba(255,255,255,.75);margin-top:36px">{cfg.get('cover_sub','')}</div>
 <div style="flex:1;position:relative;min-height:360px"><div style="position:absolute;left:50%;top:50%;width:620px;height:620px;margin:-310px 0 0 -310px;border-radius:50%;background:radial-gradient(circle,rgba(16,185,129,.35),rgba(16,185,129,0) 65%)"></div>
  <img src="{cv}" style="position:absolute;left:50%;top:50%;width:440px;height:440px;margin:-220px 0 0 -220px"></div></div>'''
    open(cover_out, 'w').write(page(extra, script=False))
    print('wrote', cover_out)

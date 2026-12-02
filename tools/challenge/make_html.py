#!/usr/bin/env python3
"""Build the £500-challenge reel page (notebook style) from a JSON config.
usage: make_html.py config.json build_dir out.html"""
import json, sys, base64, os

cfg = json.load(open(sys.argv[1]))
B = sys.argv[2]
icons = json.load(open(f'{B}/node_modules/@iconify-json/fluent-emoji-flat/icons.json'))

def svg(name):
    ic = icons['icons'][name]
    w = ic.get('width', icons.get('width', 32)); h = ic.get('height', icons.get('height', 32))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
    return 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()

def b64(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

font = b64(f'{B}/node_modules/@fontsource/caveat-brush/files/caveat-brush-latin-400-normal.woff2', 'font/woff2')
font_ext = b64(f'{B}/node_modules/@fontsource/caveat-brush/files/caveat-brush-latin-ext-400-normal.woff2', 'font/woff2')
shot = b64(cfg['screenshot'], 'image/png')
hand = svg('writing-hand-medium'); bulb = svg('light-bulb')

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:CB;src:url({font}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122;}}
@font-face{{font-family:CB;src:url({font_ext}) format('woff2');unicode-range:U+0100-024F,U+1E00-1EFF,U+20A0-20AB,U+20AD-20CF;}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{font-family:CB,cursive;color:#22336b;position:relative;
 background-color:#f9efe3;
 background-image:linear-gradient(90deg,transparent 116px,#e8a0a0 116px,#e8a0a0 119px,transparent 119px),
 repeating-linear-gradient(180deg,transparent 0 46px,#b9c6e4 46px 48px);}}
.hole{{position:absolute;left:40px;width:34px;height:34px;border-radius:50%;background:#1d1d1f}}
.scene{{position:absolute;inset:0}}
.w{{position:absolute;white-space:nowrap;line-height:1}}
.title{{left:150px;top:40px;font-size:128px}}
.hl{{position:absolute;left:140px;top:170px;width:750px;height:42px;background:#f6dc55;opacity:.85;border-radius:6px}}
.sub{{left:155px;top:215px;font-size:66px}}
.card{{position:absolute;left:100px;top:315px;width:885px;height:670px;background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.18);transform:rotate(.4deg);overflow:hidden}}
.win{{position:absolute;left:22px;top:18px;width:841px;height:560px;overflow:hidden}}
.shot{{position:absolute;left:0;top:0;width:841px}}
.tape{{position:absolute;width:190px;height:52px;background:rgba(246,220,85,.75);}}
.cap{{position:absolute;left:52px;top:598px;font-size:46px;white-space:nowrap}}
.ring{{position:absolute;border:5px solid #c8262b;border-radius:50%}}
.stat{{font-size:100px;left:160px}}
.red{{color:#d8302d}}
.bar{{position:absolute;left:180px;top:1395px;width:805px;height:40px;border:4px dashed #22336b;border-radius:10px}}
.fill{{position:absolute;left:8px;top:6px;height:20px;background:#d8302d;border-radius:6px}}
.tick{{position:absolute;top:1435px;width:4px;height:34px;background:#22336b}}
.tl{{position:absolute;top:1490px;font-size:50px;transform:translateX(-50%)}}
.hand{{position:absolute;width:150px;height:150px;pointer-events:none}}
.handle{{position:absolute;right:65px;top:1840px;font-size:44px}}
.note{{position:absolute;left:150px;top:200px;width:800px;height:640px;background:#fbe27a;box-shadow:0 8px 20px rgba(0,0,0,.18);transform:rotate(-.6deg)}}
.tip{{font-size:76px}}
</style></head><body>
<div class="hole" style="top:180px"></div><div class="hole" style="top:700px"></div><div class="hole" style="top:1220px"></div><div class="hole" style="top:1740px"></div>
<div id="s1" class="scene">
 <div class="hl"></div>
 <div class="w title">£500 challenge</div>
 <div class="w sub">in 50 days, from my Amazon book</div>
 <div class="card" id="card"><div class="win"><img class="shot" id="shot" src="{shot}">
   <div id="rings"></div></div>
   <div class="cap">my KDP orders report, {cfg['date_short']}</div></div>
 <div class="tape" style="left:440px;top:290px"></div>
 <div id="stats"></div>
 <div class="bar" id="bar"><div class="fill" id="fill"></div></div>
 <div id="ticks"></div>
 <div class="handle w">@smartmoneyuk_</div>
</div>
<div id="s2" class="scene" style="display:none">
 <div class="w title" style="top:45px">Tip of the da<span style="position:relative">y<img src="{bulb}" style="position:absolute;left:-10px;top:-30px;width:80px"></span></div>
 <div class="note"></div><div class="tape" style="left:460px;top:170px;width:200px"></div>
 <div id="tips"></div>
 <div class="handle w">@smartmoneyuk_</div>
</div>
<img class="hand" id="hand" src="{hand}" style="display:none">
<script>
const C={json.dumps(cfg)};
const S2=C.scene2;
function mk(parent,txt,cls,x,y,size){{const d=document.createElement('div');d.className='w '+(cls||'');d.textContent=txt;d.style.left=x+'px';d.style.top=y+'px';if(size)d.style.fontSize=size+'px';document.getElementById(parent).appendChild(d);return d;}}
// layout lines: [text, class, x, y, size, t0, t1, scene]
const L=[];
for(const l of C.lines) L.push(Object.assign({{el:mk(l.scene==2?'tips':'stats',l.text,l.cls||'',l.x,l.y,l.size)}},l));
const rings=C.rings.map(r=>{{const d=document.createElement('div');d.className='ring';Object.assign(d.style,{{left:r.x+'px',top:r.y+'px',width:r.w+'px',height:r.h+'px'}});document.getElementById('rings').appendChild(d);return Object.assign({{el:d}},r);}});
const tk=document.getElementById('ticks');
for(let i=0;i<=5;i++){{const x=184+i*(797/5);const t=document.createElement('div');t.className='tick';t.style.left=(x-2)+'px';tk.appendChild(t);const l=document.createElement('div');l.className='tl';l.style.left=x+'px';l.textContent='£'+(i*100);tk.appendChild(l);}}
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const ease=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
window.setTime=function(t){{
  const sc2=t>=S2;
  document.getElementById('s1').style.display=sc2?'none':'block';
  document.getElementById('s2').style.display=sc2?'block':'none';
  // card fade/slide in
  const ci=ease(clamp((t-0.1)/0.7,0,1));
  const card=document.getElementById('card');card.style.opacity=ci;card.style.transform=`rotate(.4deg) translateY(${{(1-ci)*40}}px)`;
  // pan screenshot
  let pan=0;for(const p of C.pans){{if(t>=p.t0){{const q=ease(clamp((t-p.t0)/p.d,0,1));pan=p.from+(p.to-p.from)*q;}}}}
  document.getElementById('shot').style.transform=`translateY(${{-pan}}px)`;
  document.getElementById('rings').style.transform=`translateY(${{-pan}}px)`;
  for(const r of rings){{const p=clamp((t-r.t)/0.35,0,1);r.el.style.opacity=p>0?1:0;r.el.style.clipPath=`polygon(50% 50%, 0 0, ${{p*200}}% 0, ${{p*200}}% ${{p*200}}%, 0 ${{p*200}}%)`;r.el.style.display=(t>=r.t && (r.t_end==null||t<r.t_end))?'block':'none';}}
  // progress bar
  const bp=ease(clamp((t-C.bar.t0)/(C.bar.t1-C.bar.t0),0,1));
  document.getElementById('bar').style.opacity=t>=C.bar.t0-0.3?clamp((t-C.bar.t0+0.3)/0.3,0,1):0;
  document.getElementById('ticks').style.opacity=document.getElementById('bar').style.opacity;
  document.getElementById('fill').style.width=(bp*Math.max(C.bar.frac*789,14))+'px';
  // lines write-on
  const hand=document.getElementById('hand');let hx=null,hy=null;
  for(const l of L){{const onScene=(l.scene==2)==sc2;const p=clamp((t-l.t0)/(l.t1-l.t0),0,1);
    const w=l.el.offsetWidth,h=l.el.offsetHeight;
    l.el.style.clipPath=`inset(-20px ${{(1-p)*(w+40)-20}}px -30px -20px)`;
    if(onScene&&p>0&&p<1){{hx=l.x+w*p-28;hy=l.y+h*0.55-110;}}}}
  if(hx!==null){{hand.style.display='block';hand.style.left=hx+'px';hand.style.top=hy+'px';}}else hand.style.display='none';
}};
document.fonts.ready.then(()=>{{window.ready=true;}});
</script></body></html>'''
open(sys.argv[3], 'w').write(html)

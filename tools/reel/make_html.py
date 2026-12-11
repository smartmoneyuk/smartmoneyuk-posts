#!/usr/bin/env python3
"""Build a Smart Money UK reel page (the reel05-14 look) from a config + word timings.
usage: make_html.py config.json words.json node_modules_dir out.html

config: {"bg": "#1f9d55", "bg2": "#157a41", "ink": "#ffffff", "accent": "#ffd23f",
         "badge_ink": "#1d1d1f", "duration": 27.0,
         "scenes": [{"t": 0, "badge": null, "head": "TITLE", "sub": "small line",
                     "main": "wrapped-gift", "left": "envelope", "right": "christmas-tree"}, ...]}
Scene "t" is its start time in seconds. Icons are names from @iconify-json/fluent-emoji-flat."""
import json, sys, base64

cfg = json.load(open(sys.argv[1])); words = json.load(open(sys.argv[2]))
NM = sys.argv[3]; out = sys.argv[4]
icons = json.load(open(f'{NM}/@iconify-json/fluent-emoji-flat/icons.json'))

def icon(name):
    ic = icons['icons'][name]
    w = ic.get('width', icons.get('width', 32)); h = ic.get('height', icons.get('height', 32))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
    return 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()

def font(path):
    return 'data:font/woff2;base64,' + base64.b64encode(open(f'{NM}/@fontsource/{path}', 'rb').read()).decode()

for sc in cfg['scenes']:
    for k in ('main', 'left', 'right'):
        if sc.get(k): sc[k + '_src'] = icon(sc[k])

# caption chunks: up to 3 words, break after punctuation or a pause
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    brk = (len(cur) >= 3 or w['w'][-1:] in '.,?!:' or nxt is None or nxt['s'] - w['e'] > 0.25
           or len(' '.join(x['w'] for x in cur)) > 16)
    if brk:
        chunks.append(cur); cur = []
for c in chunks:
    for w in c:
        w['w'] = w['w'].strip('.,?!:"').upper()

cfg.setdefault('cap_accent', cfg['accent'])
C = dict(cfg); C['chunks'] = chunks
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:M;font-weight:800;src:url({font('montserrat/files/montserrat-latin-800-normal.woff2')})}}
@font-face{{font-family:M;font-weight:900;src:url({font('montserrat/files/montserrat-latin-900-normal.woff2')})}}
@font-face{{font-family:P;font-weight:500;src:url({font('poppins/files/poppins-latin-500-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{background:radial-gradient(circle at 50% 35%,{cfg['bg']} 0%,{cfg['bg2']} 100%);color:{cfg['ink']};position:relative}}
.blob{{position:absolute;border-radius:50%;background:rgba(255,255,255,.13)}}
#bars{{position:absolute;left:60px;right:60px;top:52px;display:flex;gap:16px}}
.bar{{flex:1;height:8px;border-radius:4px;background:rgba(255,255,255,.35);overflow:hidden}}
.bar i{{display:block;height:100%;width:0;background:{cfg['accent']}}}
#logo{{position:absolute;left:60px;top:108px;display:flex;align-items:center;gap:16px;font:800 34px M;letter-spacing:1px}}
#logo .c{{width:50px;height:50px;border-radius:50%;background:{cfg['accent']};color:{cfg['badge_ink']};display:flex;align-items:center;justify-content:center;font:900 30px M}}
.scene{{position:absolute;inset:0;opacity:0}}
.badge{{position:absolute;left:60px;top:222px;width:96px;height:96px;border-radius:18px;background:{cfg['accent']};color:{cfg['badge_ink']};font:900 64px M;display:flex;align-items:center;justify-content:center}}
.head{{position:absolute;left:60px;right:60px;font:900 96px/1.0 M;text-transform:uppercase}}
.sub{{position:absolute;left:62px;right:60px;font:500 46px/1.3 P}}
.disc{{position:absolute;left:190px;top:640px;width:700px;height:700px;border-radius:50%;background:#fff;box-shadow:0 26px 0 rgba(0,0,0,.12)}}
.disc img{{position:absolute;left:115px;top:115px;width:470px;height:470px}}
.side{{position:absolute;width:190px;height:190px}}
#cap{{position:absolute;left:40px;right:40px;top:1440px;text-align:center;font:900 98px/1.08 M;color:#fff;
 -webkit-text-stroke:14px #1d1d1f;paint-order:stroke fill;text-transform:uppercase}}
#cap span.on{{color:{cfg['cap_accent']}}}
</style></head><body>
<div class="blob" style="left:760px;top:250px;width:520px;height:520px"></div>
<div class="blob" style="left:-160px;top:1180px;width:420px;height:420px"></div>
<div class="blob" style="left:700px;top:1700px;width:300px;height:300px"></div>
<div id="bars"></div>
<div id="logo"><div class="c">£</div>SMART MONEY UK</div>
<div id="scenes"></div>
<div id="cap"></div>
<script>
const C={json.dumps(C)};
const S=C.scenes, N=S.length;
const bars=document.getElementById('bars');
S.forEach((s,i)=>{{const b=document.createElement('div');b.className='bar';b.innerHTML='<i></i>';bars.appendChild(b);
 const d=document.createElement('div');d.className='scene';d.id='s'+i;
 const top = s.badge? 350 : 222;
 let h='';
 if(s.badge) h+=`<div class="badge">${{s.badge}}</div>`;
 h+=`<div class="head" style="top:${{top}}px">${{s.head}}</div>`;
 const lines = Math.ceil(s.head.length/ (s.head_wrap||17));
 h+=`<div class="sub" style="top:${{top+ lines*98 + 24}}px">${{s.sub||''}}</div>`;
 h+=`<div class="disc"><img class="mainimg" src="${{s.main_src}}"></div>`;
 if(s.left_src) h+=`<img class="side l" src="${{s.left_src}}" style="left:70px;top:700px">`;
 if(s.right_src) h+=`<img class="side r" src="${{s.right_src}}" style="left:820px;top:1160px">`;
 d.innerHTML=h; document.getElementById('scenes').appendChild(d);
}});
let laid=false;
window.layout=layout;
function layout(){{document.querySelectorAll('.scene').forEach(d=>{{
 const hd=d.querySelector('.head'); let fs=96; hd.style.fontSize=fs+'px';
 while(hd.offsetHeight>2*fs*1.02+4 && fs>60){{fs-=4;hd.style.fontSize=fs+'px'}}
 d.querySelector('.sub').style.top=(hd.offsetTop+hd.offsetHeight+22)+'px';}}); laid=true;}}
function ease(x){{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)}}
function back(x){{x=Math.max(0,Math.min(1,x));const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}}
window.setT=function(t){{
 if(!laid && document.fonts.status==='loaded') layout();
 let cur=0; S.forEach((s,i)=>{{if(t>=s.t)cur=i}});
 S.forEach((s,i)=>{{
  const end = i+1<N? S[i+1].t : C.duration;
  const f = Math.max(0,Math.min(1,(t-s.t)/(end-s.t)));
  bars.children[i].firstChild.style.width = (t>=end?100:(t>=s.t?f*100:0))+'%';
  const el=document.getElementById('s'+i);
  if(i!==cur){{el.style.opacity=0;return}}
  const k=t-s.t; el.style.opacity=1;
  const q=el.querySelectorAll('.badge,.head,.sub');
  q.forEach((n,j)=>{{const a=ease((k-j*0.08)/0.35);n.style.opacity=a;n.style.transform=`translateY(${{(1-a)*40}}px)`}});
  const disc=el.querySelector('.disc');const b=back(k/0.45);disc.style.transform=`scale(${{0.6+0.4*b}})`;disc.style.opacity=ease(k/0.2);
  el.querySelector('.mainimg').style.transform=`translateY(${{Math.sin(t*2.2)*10}}px) rotate(${{Math.sin(t*1.6)*2.5}}deg)`;
  el.querySelectorAll('.side').forEach((n,j)=>{{const a=back((k-0.2-j*0.1)/0.4);n.style.opacity=ease((k-0.2-j*0.1)/0.2);
    n.style.transform=`scale(${{a}}) translateY(${{Math.sin(t*2+j*2)*14}}px) rotate(${{(j?1:-1)*8+Math.sin(t*1.7+j)*6}}deg)`}});
 }});
 const cap=document.getElementById('cap'); let html='';
 for(const ch of C.chunks){{
  const st=ch[0].s, en=ch[ch.length-1].e+0.2;
  if(t>=st-0.05 && t<en){{
   const k=t-st; let on=-1; ch.forEach((w,j)=>{{if(t>=w.s-0.03)on=j}});
   html=ch.map((w,j)=>`<span class="${{j===on?'on':''}}">${{w.w}}</span>`).join(' ');
   cap.style.transform=`scale(${{0.85+0.15*back(k/0.18)}})`; break;}}
 }}
 cap.innerHTML=html;
}};
setT(0);
</script></body></html>'''
open(out, 'w').write(html)
print('wrote', out)

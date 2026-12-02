const {chromium}=require('playwright');
(async()=>{const [html,outdir,fps,dur,only]=process.argv.slice(2);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+html);await p.waitForFunction('window.ready');
const times=only?only.split(',').map(Number):[...Array(Math.round(dur*fps)).keys()].map(i=>i/fps);
let i=0;for(const t of times){await p.evaluate(t=>setTime(t),t);
await p.screenshot({path:`${outdir}/${only?('chk_'+t):String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});i++;}
await b.close();})();

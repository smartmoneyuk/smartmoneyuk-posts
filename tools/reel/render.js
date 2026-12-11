// usage: node render.js page.html audio.m4a duration out.mp4 [fps]
// Screenshots each frame of the page (window.setT) and muxes it with the voice into a 1080x1920 H.264/AAC reel.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const [html, audio, dur, out, fpsArg] = process.argv.slice(2);
  const fps = Number(fpsArg || 30), n = Math.ceil(Number(dur) * fps);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(async () => { await document.fonts.load('900 96px M'); await document.fonts.load('800 34px M'); await document.fonts.load('500 46px P'); await document.fonts.ready; window.layout && window.layout(); });
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'apad', '-t', String(n / fps),
    '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.setT(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('rendered', out, n, 'frames');
})();

// Drives the stick-figure skill's page with the preinstalled Node Playwright (same frame loop as the skill's render.py).
// usage: node noderender.js page.html out.(mp4|png) [stillSeconds|end]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const [page_, out, still] = process.argv.slice(2);
const html = fs.readFileSync(page_);
const srv = http.createServer((q, r) => { r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(html); });
srv.listen(0, '127.0.0.1', async () => {
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--force-color-profile=srgb', '--font-render-hinting=none', '--hide-scrollbars', '--mute-audio', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript('window.__RENDERER__ = true;');
  page.on('pageerror', e => console.log('page error', e.message));
  await page.goto(`http://127.0.0.1:${port}/`);
  await page.waitForFunction('window.ready === true || !!window.renderError', null, { timeout: 180000 });
  const err = await page.evaluate('window.renderError || null'); if (err) { console.log('render error', err); process.exit(1); }
  const D = Number(await page.evaluate('window.DURATION || 6'));
  const frame = async (t, type) => { await page.evaluate(t => Promise.resolve(window.render(t)), t); return page.screenshot(type === 'png' ? { type: 'png' } : { type: 'jpeg', quality: 95 }); };
  if (still !== undefined) {
    const t = still === 'end' ? D : Math.min(Math.max(Number(still), 0), D);
    fs.writeFileSync(out, await frame(t, 'png')); console.log('still', out, t);
  } else {
    const fps = 30, n = Math.round(D * fps);
    const ff = spawn(require('child_process').execSync("python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'").toString().trim(),
      ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', String(fps), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { const b = await frame(i / fps, 'jpeg'); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('video', out, n, 'frames', (n / fps).toFixed(2), 's');
  }
  await browser.close(); srv.close(); process.exit(0);
});

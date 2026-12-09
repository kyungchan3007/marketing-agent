// 내 사이트를 휴대폰 화면 크기로 캡처한다 (릴스의 "폰 화면" 장면용). Node.js 22 이상, Chrome 필요.
//
//   node tools/capture_site.mjs <출력 폴더> <이름>=<주소> [<이름>=<주소> ...]
//   예: node tools/capture_site.mjs content/reels/2026-12-09-sale/site home=https://example.com price=https://example.com/price
//
// 결과: <출력 폴더>/<이름>.png (휴대폰 화면 너비 430의 3배 해상도, 세로는 최대 3000까지). 화면 아래쪽에 붙어 있는 버튼·배너는 가려서 찍는다.
// Chrome 위치가 다르면 CHROME_PATH 환경 변수로 알려 준다.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const [out, ...pages] = process.argv.slice(2);
if (!out || !pages.length) {
  console.error('사용법: node tools/capture_site.mjs <출력 폴더> <이름>=<주소> ...');
  process.exit(1);
}
const candidates = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].filter(Boolean);
const chrome = candidates.find(p => fs.existsSync(p));
if (!chrome) { console.error('Chrome을 찾지 못했어요. CHROME_PATH 환경 변수로 위치를 알려 주세요.'); process.exit(1); }

fs.mkdirSync(out, { recursive: true });
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'capture-site-'));
const port = 9300 + Math.floor(Math.random() * 500);
const ch = spawn(chrome, ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', `--user-data-dir=${profile}`, 'about:blank']);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const done = async code => {
  const exited = new Promise(r => ch.once('exit', r));
  ch.kill();
  await Promise.race([exited, sleep(3000)]);
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}
  process.exit(code);
};

try {
  let list;
  for (let i = 0; i < 20 && !list; i++) {
    await sleep(500);
    try { list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); } catch {}
  }
  if (!list) throw new Error('Chrome이 시작되지 않았어요');
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise(r => (ws.onopen = r));
  let id = 0; const pend = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 430, height: 932, deviceScaleFactor: 3, mobile: true });
  await send('Emulation.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
  for (const p of pages) {
    const i = p.indexOf('=');
    const name = p.slice(0, i), url = p.slice(i + 1);
    if (i < 1 || !/^https?:\/\//.test(url)) { console.error(`형식이 틀렸어요: ${p} (이름=https://주소)`); continue; }
    await send('Page.navigate', { url });
    await sleep(6000);
    await send('Runtime.evaluate', { expression: "[...document.querySelectorAll('body *')].forEach(e=>{const c=getComputedStyle(e);if((c.position==='fixed'||c.position==='sticky')&&e.getBoundingClientRect().top>300)e.style.display='none'})" });
    await sleep(500);
    const h = (await send('Runtime.evaluate', { expression: 'document.documentElement.scrollHeight', returnByValue: true })).result.result.value;
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: 430, height: Math.min(h, 3000), scale: 1 } });
    fs.writeFileSync(path.join(out, `${name}.png`), Buffer.from(s.result.data, 'base64'));
    console.log('저장:', path.join(out, `${name}.png`));
  }
  await done(0);
} catch (e) {
  console.error('캡처 실패:', e.message);
  await done(1);
}

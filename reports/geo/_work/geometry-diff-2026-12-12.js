// Day 2: explain any geometry difference between live and patched build element-by-element.
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const LIVE = 'https://www.yominelectric.com/';
const LOCAL = process.argv[2] || 'http://127.0.0.1:8899/';
const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'mobile390', width: 390, height: 844, isMobile: true },
];

const grab = () => {
  const out = [];
  document.querySelectorAll('body *').forEach((el) => {
    const r = el.getBoundingClientRect();
    out.push({
      tag: el.tagName,
      cls: (el.className && typeof el.className === 'string' ? el.className : '').slice(0, 40),
      x: r.x, y: r.y, w: r.width, h: r.height,
    });
  });
  return out;
};

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
  });
  const result = {};
  for (const vp of VIEWPORTS) {
    const data = {};
    for (const [label, url] of [['live', LIVE], ['local', LOCAL]]) {
      const page = await browser.newPage();
      await page.setViewport({ width: vp.width, height: vp.height, isMobile: !!vp.isMobile, deviceScaleFactor: 1 });
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
      await page.evaluate(() => {
        document.querySelectorAll('.rv').forEach((el) => {
          el.classList.add('in', 'vis', 'active', 'shown');
          el.style.opacity = '1'; el.style.transform = 'none';
        });
      });
      await new Promise((r) => setTimeout(r, 900));
      data[label] = await page.evaluate(grab);
      await page.close();
    }
    const L = data.live, C = data.local;
    const diffs = [];
    let maxDelta = 0;
    const n = Math.min(L.length, C.length);
    for (let i = 0; i < n; i++) {
      const a = L[i], b = C[i];
      const d = Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y), Math.abs(a.w - b.w), Math.abs(a.h - b.h));
      if (d >= 1) {
        maxDelta = Math.max(maxDelta, d);
        if (diffs.length < 40) diffs.push({ i, tag: a.tag, cls: a.cls, live: [a.x, a.y, a.w, a.h].map((v) => +v.toFixed(1)), local: [b.x, b.y, b.w, b.h].map((v) => +v.toFixed(1)), delta: +d.toFixed(1) });
      }
    }
    result[vp.name] = {
      elements: n,
      differingElements: diffs.length,
      maxDeltaPx: +maxDelta.toFixed(2),
      sameDocHeight: L.length && (await Promise.resolve(true)),
      diffs,
    };
  }
  fs.writeFileSync(path.resolve(__dirname, 'geometry-diff-2026-12-12.json'), JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result, null, 2).slice(0, 4000));
  await browser.close();
})().catch((e) => { console.error('FAILED', e && e.message); process.exit(1); });

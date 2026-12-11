// Visual + layout-parity check for the homepage facility-area stat correction (Day 1, GEO program).
// Compares the LIVE production page with the PATCHED local build at desktop and mobile widths.
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const OUT = path.resolve(__dirname, 'shots');
const LIVE = 'https://www.yominelectric.com/';
const LOCAL = process.argv[2] || 'http://127.0.0.1:8899/';

const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'laptop', width: 1024, height: 768 },
  { name: 'mobile390', width: 390, height: 844, isMobile: true },
  { name: 'mobile360', width: 360, height: 780, isMobile: true },
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
  });
  const report = { live: LIVE, local: LOCAL, viewports: {} };

  for (const vp of VIEWPORTS) {
    report.viewports[vp.name] = {};
    for (const [label, url] of [['live', LIVE], ['local', LOCAL]]) {
      const page = await browser.newPage();
      await page.setViewport({
        width: vp.width,
        height: vp.height,
        isMobile: !!vp.isMobile,
        deviceScaleFactor: 1,
      });
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
      // Force reveal animations to their settled state so geometry is final.
      await page.evaluate(() => {
        document.querySelectorAll('.rv').forEach((el) => {
          el.classList.add('in', 'vis', 'active', 'shown');
          el.style.opacity = '1';
          el.style.transform = 'none';
        });
      });
      await new Promise((r) => setTimeout(r, 700));

      const metrics = await page.evaluate(() => {
        const grid = document.querySelector('.sgrid');
        const items = Array.from(document.querySelectorAll('.sitem'));
        const bigs = Array.from(document.querySelectorAll('.sbig'));
        const target = bigs[bigs.length - 1];
        const rect = (el) => {
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return { x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2) };
        };
        return {
          docScrollW: document.documentElement.scrollWidth,
          docClientW: document.documentElement.clientWidth,
          horizontalOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
          grid: grid ? { scrollW: grid.scrollWidth, clientW: grid.clientWidth, ...rect(grid) } : null,
          itemRects: items.map((el) => rect(el)),
          statTexts: bigs.map((el) => el.textContent.trim()),
          targetStat: target ? { text: target.textContent.trim(), rect: rect(target) } : null,
          targetComputed: target
            ? { fontSize: getComputedStyle(target).fontSize, letterSpacing: getComputedStyle(target).letterSpacing }
            : null,
        };
      });

      const band = await page.$('.sband');
      const shotName = `stats-${vp.name}-${label}.png`;
      if (band) {
        await band.screenshot({ path: path.join(OUT, shotName) });
      }
      await page.screenshot({ path: path.join(OUT, `full-${vp.name}-${label}.png`), fullPage: false });

      report.viewports[vp.name][label] = { metrics, shot: shotName };
      await page.close();
    }

    // Parity assertions between live and local at this viewport
    const L = report.viewports[vp.name].live.metrics;
    const C = report.viewports[vp.name].local.metrics;
    report.viewports[vp.name].parity = {
      sameItemCount: L.itemRects.length === C.itemRects.length,
      sameGridWidth: L.grid && C.grid ? Math.abs(L.grid.w - C.grid.w) < 0.6 : null,
      sameTargetWidth: L.targetStat && C.targetStat
        ? Math.abs(L.targetStat.rect.w - C.targetStat.rect.w) < 0.6
        : null,
      targetWidthDelta: L.targetStat && C.targetStat
        ? +(C.targetStat.rect.w - L.targetStat.rect.w).toFixed(2)
        : null,
      sameFontSize: L.targetComputed && C.targetComputed
        ? L.targetComputed.fontSize === C.targetComputed.fontSize
        : null,
      noOverflowLocal: C.horizontalOverflow === false,
      liveTexts: L.statTexts,
      localTexts: C.statTexts,
    };
  }

  fs.writeFileSync(path.resolve(__dirname, 'visual-check-2026-12-11.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report, null, 2));
  await browser.close();
})().catch((e) => {
  console.error('FAILED', e && e.message);
  process.exit(1);
});

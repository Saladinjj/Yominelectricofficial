// Day 2 (GEO program): layout-parity + rendered structured-data check.
// Change under test: Organization.sameAs gains the LinkedIn company URL (JSON-LD only).
// Verifies the patched build is visually identical to live and that the entity node is intact.
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const OUT = path.resolve(__dirname, 'shots-day2');
const LIVE = 'https://www.yominelectric.com/';
const LOCAL = process.argv[2] || 'http://127.0.0.1:8899/';

const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'mobile390', width: 390, height: 844, isMobile: true },
];

const fingerprint = () => {
  // Geometry fingerprint of every element that can affect layout, rounded to 1px.
  const els = Array.from(document.querySelectorAll('body *'));
  const boxes = els.map((el) => {
    const r = el.getBoundingClientRect();
    return `${el.tagName}:${Math.round(r.x)},${Math.round(r.y)},${Math.round(r.width)},${Math.round(r.height)}`;
  });
  return {
    docHeight: document.documentElement.scrollHeight,
    docWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
    elementCount: boxes.length,
    boxesHash: boxes.join('|'),
    jsonld: Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map((s) => s.textContent),
    title: document.title,
    canonical: (document.querySelector('link[rel=canonical]') || {}).href || null,
    h1Count: document.querySelectorAll('h1').length,
    navLinks: document.querySelectorAll('nav a').length,
  };
};

const crypto = require('crypto');
const h = (s) => crypto.createHash('sha1').update(s).digest('hex').slice(0, 12);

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
      await page.setViewport({ width: vp.width, height: vp.height, isMobile: !!vp.isMobile, deviceScaleFactor: 1 });
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
      await page.evaluate(() => {
        document.querySelectorAll('.rv').forEach((el) => {
          el.classList.add('in', 'vis', 'active', 'shown');
          el.style.opacity = '1';
          el.style.transform = 'none';
        });
      });
      await new Promise((r) => setTimeout(r, 900));
      const m = await page.evaluate(fingerprint);
      await page.screenshot({ path: path.join(OUT, `full-${vp.name}-${label}.png`), fullPage: true });
      report.viewports[vp.name][label] = {
        docHeight: m.docHeight,
        docWidth: m.docWidth,
        clientWidth: m.clientWidth,
        overflow: m.overflow,
        elementCount: m.elementCount,
        boxesHash: h(m.boxesHash),
        jsonldBlocks: m.jsonld.length,
        title: m.title,
        canonical: m.canonical,
        h1Count: m.h1Count,
        navLinks: m.navLinks,
        org: (() => {
          for (const raw of m.jsonld) {
            try {
              const o = JSON.parse(raw);
              if (o['@type'] === 'Organization') return { name: o.name, sameAs: o.sameAs, telephone: o.contactPoint && o.contactPoint[0] && o.contactPoint[0].telephone };
            } catch (e) { /* ignore */ }
          }
          return null;
        })(),
      };
      await page.close();
    }
    const L = report.viewports[vp.name].live;
    const C = report.viewports[vp.name].local;
    report.viewports[vp.name].parity = {
      sameDocHeight: L.docHeight === C.docHeight,
      heightDelta: C.docHeight - L.docHeight,
      sameElementCount: L.elementCount === C.elementCount,
      geometricallyIdentical: L.boxesHash === C.boxesHash,
      sameCanonical: L.canonical === C.canonical,
      sameTitle: L.title === C.title,
      localOverflow: C.overflow,
      liveOverflow: L.overflow,
      sameAsLocal: C.org && C.org.sameAs,
      sameAsLive: L.org && L.org.sameAs,
    };
  }

  fs.writeFileSync(path.resolve(__dirname, 'visual-check-2026-12-12.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report.viewports, null, 2));
  await browser.close();
})().catch((e) => {
  console.error('FAILED', e && e.message);
  process.exit(1);
});

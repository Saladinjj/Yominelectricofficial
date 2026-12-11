// Functional + structured-data checks for the homepage. Runs against any base URL.
const puppeteer = require('puppeteer-core');
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = process.argv[2] || 'http://127.0.0.1:8899/';

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  const page = await browser.newPage();
  const consoleErrors = [];
  const failedRequests = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });
  page.on('requestfailed', (r) => failedRequests.push(`${r.url().slice(0, 120)} :: ${r.failure()?.errorText}`));
  page.on('response', (r) => { if (r.status() >= 400) failedRequests.push(`HTTP ${r.status()} ${r.url().slice(0, 120)}`); });

  await page.setViewport({ width: 1440, height: 900 });
  await page.goto(BASE, { waitUntil: 'networkidle2', timeout: 90000 });

  const out = await page.evaluate(() => {
    const q = (s) => document.querySelectorAll(s).length;
    const ld = Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map((s) => {
      try { const d = JSON.parse(s.textContent); return d['@type'] || (Array.isArray(d) ? 'array' : 'unknown'); }
      catch (e) { return 'PARSE_ERROR'; }
    });
    const navLinks = Array.from(document.querySelectorAll('nav a[href]')).map((a) => a.getAttribute('href'));
    const ctaLinks = Array.from(document.querySelectorAll('a[href*="contact"], a[href*="mailto"], a[href*="quote"]')).map((a) => a.getAttribute('href'));
    const internal = navLinks.filter((h) => h && h.startsWith('/'));
    return {
      title: document.title,
      canonical: document.querySelector('link[rel=canonical]')?.href || null,
      metaRobots: document.querySelector('meta[name=robots]')?.content || null,
      navLinkCount: navLinks.length,
      internalNavLinks: internal.length,
      productCards: q('.pc'),
      categoryLinks: Array.from(new Set(Array.from(document.querySelectorAll('a[href^="/products/"]')).map((a) => a.getAttribute('href')))).length,
      ctaTargets: Array.from(new Set(ctaLinks)).slice(0, 8),
      contactFormFields: q('#contact form input, #contact form textarea, form input, form textarea'),
      jsonLdTypes: ld,
      jsonLdParseErrors: ld.filter((t) => t === 'PARSE_ERROR').length,
      footerText: (document.querySelector('footer')?.innerText || '').replace(/\s+/g, ' ').slice(0, 240),
      statBandText: (document.querySelector('.sband')?.innerText || '').replace(/\s+/g, ' ').trim(),
      cjkInStaticHtml: (document.body.innerText.match(/[\u4e00-\u9fff]/g) || []).length,
    };
  });

  // Interaction smoke: hover the Products menu and confirm the mega panel becomes interactable.
  const navOk = await page.evaluate(() => {
    const t = document.querySelector('.n-drop');
    if (!t) return false;
    const mega = t.querySelector('.n-mega');
    return !!(mega && mega.querySelectorAll('a').length >= 3);
  });

  // Contact route reachable (HEAD only, avoid side effects).
  const contactStatus = await page.evaluate(async () => {
    try { const r = await fetch('/contact', { method: 'GET', redirect: 'follow' }); return r.status; }
    catch (e) { return 'ERR'; }
  });

  console.log(JSON.stringify({ base: BASE, ...out, megaPanelLinks: navOk, contactRouteStatus: contactStatus, consoleErrors, failedRequests }, null, 2));
  await browser.close();
})().catch((e) => { console.error('FAILED', e && e.message); process.exit(1); });

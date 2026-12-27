import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = new URL(process.env.WIKI_URL || 'https://yuanaruru.com/reverse1999-wiki/');
if (!['https:', 'http:'].includes(base.protocol) || base.username || base.password || base.search || base.hash || !base.pathname.endsWith('/')) {
  throw new Error('WIKI_URL must be an HTTP(S) directory URL without credentials, query or fragment.');
}
const routes = {
  home: '',
  'arcanist-en': 'arcanists/sonetto/',
  'arcanist-zh-tw': 'zh-tw/arcanists/sonetto/',
  'arcanist-zh-cn': 'zh-cn/arcanists/sonetto/',
  'arcanist-ja': 'ja/arcanists/sonetto/',
  'arcanist-ko': 'ko/arcanists/sonetto/',
  'story-long-zh-tw': 'zh-tw/story/floor-it-to-the-golden-city/02/',
  'resonance-zh-tw': 'zh-tw/systems/resonance/',
  'statuses-zh-tw': 'zh-tw/systems/statuses/',
};
const profiles = {
  desktop: { viewport: { width: 1440, height: 900 } },
  mobile: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};
const rounds = Number(process.env.ROUNDS || 3);
const mode = process.env.PROFILE || 'desktop';
const output = process.argv[2] || 'metrics/samples.json';
const selected = process.env.ROUTES?.split(',') ??
  ['home', 'arcanist-en', 'arcanist-zh-tw', 'story-long-zh-tw', 'resonance-zh-tw', 'statuses-zh-tw'];
if (!Object.hasOwn(profiles, mode) || selected.some((route) => !Object.hasOwn(routes, route)) ||
    !Number.isSafeInteger(rounds) || rounds < 1) {
  throw new Error('Check the PROFILE, ROUTES or ROUNDS environment variable.');
}
const throttle = mode === 'mobile' && process.env.THROTTLE !== '0';

function group(url, type) {
  if (type === 'Document') return 'html';
  if (type === 'Font') return 'font';
  if (type === 'Stylesheet') return 'css';
  if (type === 'Image') return 'image';
  if (type === 'Script') return 'js';
  if (url.includes('/pagefind/')) return 'pagefind';
  return 'other';
}

async function measure(page, url, useSearch) {
  const cdp = await page.context().newCDPSession(page);
  const requests = new Map();
  const consoleErrors = {};
  const errors = {};
  const addError = (name) => errors[name] = (errors[name] || 0) + 1;
  page.on('pageerror', () => consoleErrors.uncaught = (consoleErrors.uncaught || 0) + 1);
  page.on('console', (msg) => {
    if (msg.type() === 'error') consoleErrors.console = (consoleErrors.console || 0) + 1;
  });
  let searching = false;
  await page.addInitScript(() => {
    window.measurement = { lcp: null, lcpTag: null, cls: 0 };
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.measurement.lcp = e.startTime;
        window.measurement.lcpTag = e.element?.tagName ?? null;
      }
    }).observe({ type: 'largest-contentful-paint', buffered: true });
    // Raw sum before the fixed observation point, not the Web Vitals session metric.
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) if (!e.hadRecentInput) window.measurement.cls += e.value;
    }).observe({ type: 'layout-shift', buffered: true });
  });
  await cdp.send('Network.enable');
  if (throttle) {
    await cdp.send('Network.emulateNetworkConditions', {
      offline: false, latency: 150, downloadThroughput: 200_000, uploadThroughput: 93_750,
    });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  }
  cdp.on('Network.requestWillBeSent', ({ requestId, request }) => {
    requests.set(requestId, { url: request.url, bytes: 0, cache: false, search: searching });
  });
  cdp.on('Network.responseReceived', ({ requestId, response, type }) => {
    const row = requests.get(requestId);
    if (!row) return;
    row.status = response.status;
    row.type = group(response.url, type);
    row.cache ||= response.fromDiskCache || response.fromServiceWorker || response.fromPrefetchCache || false;
    const header = (name) => Object.entries(response.headers).find(([key]) => key.toLowerCase() === name)?.[1];
    row.encoding = header('content-encoding') || null;
    row.cacheControl = header('cache-control') || null;
  });
  cdp.on('Network.responseReceivedExtraInfo', ({ requestId, statusCode }) => {
    const row = requests.get(requestId);
    if (row) row.wireStatus = statusCode;
  });
  cdp.on('Network.requestServedFromCache', ({ requestId }) => {
    if (requests.has(requestId)) requests.get(requestId).cache = true;
  });
  cdp.on('Network.loadingFinished', ({ requestId, encodedDataLength }) => {
    const row = requests.get(requestId);
    if (row) row.bytes = encodedDataLength;
  });
  cdp.on('Network.loadingFailed', ({ requestId, errorText }) => {
    const row = requests.get(requestId);
    if (row) row.failed = true;
    addError(errorText);
  });

  await page.goto(url, { waitUntil: 'load', timeout: 45_000 });
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await page.waitForTimeout(400);
  const observed = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    const pos = (selector) => {
      const node = document.querySelector(selector);
      return node ? new TextEncoder().encode(node.outerHTML).length : null;
    };
    const tables = Array.from(document.querySelectorAll('main table'));
    return {
      ...window.measurement,
      fcp: performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? null,
      ttfb: nav.responseStart,
      dcl: nav.domContentLoadedEventEnd,
      load: nav.loadEventEnd,
      htmlBody: nav.decodedBodySize,
      htmlEncoded: nav.encodedBodySize,
      sidebarBytes: pos('.sidebar-content'),
      articleBytes: pos('.sl-markdown-content'),
      sidebarLinks: document.querySelectorAll('.sidebar-content a').length,
      tables: tables.length,
      tableRowsMax: Math.max(0, ...tables.map((table) => table.rows.length)),
      overflow: document.documentElement.scrollWidth - window.innerWidth,
    };
  });
  let search;
  if (useSearch) {
    searching = true;
    const start = Date.now();
    const query = 'Sonetto';
    try {
      await page.locator('site-search button[data-open-modal]').first().click({ timeout: 6000 });
      await page.locator('.pagefind-ui__search-input').fill(query, { timeout: 6000 });
      await page.locator('.pagefind-ui__result-link').first().waitFor({ timeout: 12000 });
      search = { query, elapsedMs: Date.now() - start, firstHref: new URL(await page.locator('.pagefind-ui__result-link').first().getAttribute('href'), url).pathname };
      await page.waitForTimeout(400);
    } catch (error) {
      search = { query, timedOut: error.name === 'TimeoutError' };
    }
  }

  const totals = {};
  const fontFamilies = {};
  const cachePolicy = {};
  let external = 0;
  let revalidated = 0;
  const httpErrors = {};
  const biggest = [];
  for (const row of requests.values()) {
    const parsed = new URL(row.url);
    if (!['http:', 'https:'].includes(parsed.protocol)) continue;
    if (parsed.origin !== base.origin) external++;
    if (row.wireStatus === 304) revalidated++;
    if (row.status >= 400) httpErrors[row.status] = (httpErrors[row.status] || 0) + 1;
    const type = row.type || 'other';
    const key = row.search ? 'search' : type;
    const sum = totals[key] ??= { requests: 0, bytes: 0, cacheHits: 0 };
    sum.requests++;
    sum.bytes += row.bytes;
    sum.cacheHits += Number(row.cache);
    if (type === 'font') {
      const family = /noto-serif-([a-z]+)/.exec(parsed.pathname)?.[1] || 'other';
      const font = fontFamilies[family] ??= { requests: 0, bytes: 0 };
      font.requests++;
      font.bytes += row.bytes;
    }
    if (type === 'html' || type === 'css' || type === 'font' || type === 'image') {
      cachePolicy[type] ??= { cacheControl: row.cacheControl, encoding: row.encoding };
    }
    if (parsed.origin === base.origin) biggest.push({ path: parsed.pathname, type, bytes: row.bytes });
  }
  biggest.sort((a, b) => b.bytes - a.bytes);
  await cdp.detach();
  return { ...observed, totals, fontFamilies, cachePolicy, external, revalidated, errors, httpErrors, consoleErrors, search, largest: biggest.slice(0, 5) };
}

const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome' });
const result = { measuredAt: new Date().toISOString(), base: base.href, chrome: browser.version(), profile: mode, throttle, rounds, samples: [] };
try {
  for (let round = 1; round <= rounds; round++) {
    for (const route of selected) {
      const context = await browser.newContext(profiles[mode]);
      try {
        const url = new URL(routes[route], base).href;
        for (const state of ['cold', 'warm']) {
          const page = await context.newPage();
          const sample = await measure(page, url, process.env.SEARCH === '1' && route === 'home');
          result.samples.push({ route, url, round, state, ...sample });
          writeFileSync(output, JSON.stringify(result, null, 2) + '\n');
          console.error(`${mode} ${round} ${route} ${state}: ${sample.fcp == null ? 'N/A' : Math.round(sample.fcp)} ms FCP, ${sample.lcp == null ? 'N/A' : Math.round(sample.lcp)} ms LCP`);
          // Keep the first tab open so normal subsequent navigation can use its cache.
        }
      } finally {
        await context.close();
      }
    }
  }
} finally {
  await browser.close();
}

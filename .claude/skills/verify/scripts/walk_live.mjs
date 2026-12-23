// Read-only check of the live career app after a deploy.
// It never signs up, signs in or sends email. The one thing it submits is the public
// resume check (no account, the file is read once and never saved, 10 an hour per address).
//   node walk_live.mjs [--base https://careers.blackcatalystnetwork.ca] [--out /tmp/verify-live] [--no-upload]
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (name, dflt) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : dflt;
};
const BASE = arg('base', 'https://careers.blackcatalystnetwork.ca').replace(/\/$/, '');
const OUT = arg('out', '/tmp/verify-live');
const UPLOAD = !process.argv.includes('--no-upload');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const RESUME = path.resolve(HERE, '../../../../app/bcn_career/static/downloads/BCN-Free-ATS-Resume-Template.docx');
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

let failures = 0;
const pass = (m) => console.log(`PASS  ${m}`);
const fail = (m) => { failures++; console.log(`FAIL  ${m}`); };

const PAGES = ['/', '/careers/resume-check/', '/careers/job-titles/', '/careers/skills/',
  '/careers/work-while-you-qualify/', '/careers/resume-template/', '/careers/hiring-from-canada/',
  '/careers/before-you-arrive/', '/careers/emerging/', '/privacy/', '/terms/', '/signup/', '/login/'];

const browser = await chromium.launch();
for (const [label, opts] of [['desktop', {}], ['phone', devices['iPhone 13']]]) {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  page.on('console', (m) => {
    if (page.url().includes('/no-such-page/')) return; // the 404 check itself
    if (m.type() === 'error') fail(`${label}: console error on ${page.url()}: ${m.text()}`);
  });
  page.on('pageerror', (e) => fail(`${label}: script error on ${page.url()}: ${e.message}`));
  for (const p of PAGES) {
    const res = await page.goto(BASE + p, { waitUntil: 'networkidle' });
    if (!res || res.status() !== 200) { fail(`${label}: ${p} returned ${res && res.status()}`); continue; }
    const problems = [];
    if ((await page.locator('h1').count()) !== 1) problems.push('not exactly one h1');
    if (label === 'phone' && await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)) problems.push('scrolls sideways');
    const broken = await page.evaluate(() => [...document.images].filter((i) => i.complete && i.naturalWidth === 0).map((i) => i.src));
    if (broken.length) problems.push(`broken images: ${broken.join(', ')}`);
    problems.length ? fail(`${label}: ${p}: ${problems.join('; ')}`) : pass(`${label}: ${p}`);
  }
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(OUT, `${label}-login.png`), fullPage: true });

  if (label === 'desktop') {
    const h = (await page.goto(BASE + '/')).headers();
    for (const k of ['content-security-policy', 'strict-transport-security', 'x-content-type-options']) {
      h[k] ? pass(`header ${k}`) : fail(`missing header ${k}`);
    }
    const health = await page.goto(BASE + '/healthz/');
    (await health.text()).trim() === 'ok' ? pass('/healthz/ says ok') : fail('/healthz/ is not ok');
    const missing = await page.goto(BASE + '/no-such-page/');
    missing.status() === 404 ? pass('unknown page gives 404') : fail(`unknown page gave ${missing.status()}`);
    for (const p of ['/results/', '/profile/']) {
      await page.goto(BASE + p);
      new URL(page.url()).pathname.startsWith('/login/') ? pass(`${p} asks a visitor to sign in`) : fail(`${p} opened without signing in`);
    }
    if (UPLOAD) {
      await page.goto(BASE + '/careers/resume-check/');
      await page.setInputFiles('#check-file', RESUME);
      await page.locator('main form button[type=submit]').click();
      await page.waitForLoadState('networkidle');
      await page.waitForTimeout(1500);
      await page.screenshot({ path: path.join(OUT, 'desktop-resume-check-result.png'), fullPage: true });
      page.url().startsWith(BASE) && !(await page.locator('main').innerText()).match(/server error|something went wrong/i)
        ? pass('public resume check returns a result (see desktop-resume-check-result.png)')
        : fail('public resume check failed');
    }
  }
  await ctx.close();
}
await browser.close();
console.log(`\n${failures ? `${failures} FAILED` : 'All checks passed'}. Screenshots: ${OUT}`);
process.exit(failures ? 1 : 0);

// Walks the career app the way a new member does, then tries to break it.
// Local only: it signs up, so it refuses any host but localhost (see SKILL.md).
//   node walk_app.mjs [--base http://127.0.0.1:8000] [--mail-log /tmp/bcn-app.log] [--out /tmp/verify-app]
// Prints one line per check (PASS / FAIL / NOTE) and saves screenshots to --out.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const arg = (name, dflt) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : dflt;
};
const BASE = arg('base', 'http://127.0.0.1:8000').replace(/\/$/, '');
const MAIL_LOG = arg('mail-log', '/tmp/bcn-app.log');
const OUT = arg('out', '/tmp/verify-app');
// require, not import, so a globally installed Playwright is found too.
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '../../../..');
const RESUME = path.join(REPO, 'app/bcn_career/static/downloads/BCN-Free-ATS-Resume-Template.docx');

if (!['localhost', '127.0.0.1'].includes(new URL(BASE).hostname)) {
  console.error('walk_app.mjs signs up and uploads, so it only runs against a local app. Use walk_live.mjs for the live site.');
  process.exit(2);
}
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

let failures = 0;
const pass = (m) => console.log(`PASS  ${m}`);
const fail = (m) => { failures++; console.log(`FAIL  ${m}`); };
const note = (m) => console.log(`NOTE  ${m}`);
// Pages fade in, so wait before a screenshot or colours look washed out.
const shot = async (page, name) => {
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: true });
};

const browser = await chromium.launch();

async function newPage(opts = {}) {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  page.on('console', (m) => {
    // Chromium's XML viewer and Django's DEBUG 404 page break the CSP on purpose-free inline styles; not the app's fault.
    if (/\.xml$|no-such-page/.test(page.url()) || /status of (404|429)/.test(m.text())) return;
    if (m.type() === 'error') fail(`console error on ${page.url()}: ${m.text()}`);
  });
  page.on('pageerror', (e) => fail(`script error on ${page.url()}: ${e.message}`));
  page.on('response', (r) => {
    if (r.url().startsWith(BASE) && r.status() >= 500) fail(`${r.status()} from ${r.url()}`);
  });
  return page;
}

async function confirmLink(email) {
  // The console mail backend writes every email into the server log.
  for (let i = 0; i < 20; i++) {
    const log = fs.existsSync(MAIL_LOG) ? fs.readFileSync(MAIL_LOG, 'utf8') : '';
    const start = log.lastIndexOf(`To: ${email}`);
    if (start > -1) {
      // Undo quoted-printable line wrapping before looking for the link.
      const body = log.slice(start).split('-'.repeat(20))[0].replace(/=\r?\n/g, '').replace(/=([0-9A-F]{2})/g, (_, h) => String.fromCharCode(parseInt(h, 16)));
      const m = body.match(/https?:\/\/\S+\/confirm-email\/[^\s/]+\//);
      if (m) return new URL(m[0]).pathname;
    }
    await new Promise((r) => setTimeout(r, 500));
  }
  return null;
}

// 1. Public pages: each loads, has one h1, and shows no server error.
const PUBLIC = ['/', '/careers/resume-check/', '/careers/job-titles/', '/careers/skills/',
  '/careers/work-while-you-qualify/', '/careers/resume-template/', '/careers/hiring-from-canada/',
  '/careers/before-you-arrive/', '/careers/emerging/', '/privacy/', '/terms/', '/signup/', '/login/',
  '/forgot-password/', '/sitemap.xml', '/robots.txt', '/llms.txt', '/healthz/'];
{
  const page = await newPage();
  for (const p of PUBLIC) {
    const res = await page.goto(BASE + p);
    if (!res || res.status() !== 200) { fail(`${p} returned ${res && res.status()}`); continue; }
    if ((res.headers()['content-type'] || '').includes('html')) {
      const h1 = await page.locator('h1').count();
      if (h1 !== 1) fail(`${p} has ${h1} h1 headings`);
    }
    pass(`${p} loads`);
  }
  const missing = await page.goto(BASE + '/no-such-page/');
  missing.status() === 404 ? pass('unknown page gives 404') : fail(`unknown page gave ${missing.status()}`);
  await page.context().close();
}

// 2. A new member, start to finish.
const email = `verify+${Date.now()}@example.com`;
const password = 'Verify-pass-2026!';
const page = await newPage();
await page.goto(BASE + '/signup/');
await page.fill('#su-name', 'Verify Tester');
await page.fill('#su-email', email);
await page.fill('#su-city', 'Calgary');
await page.fill('#su-country', 'Canada');
await page.fill('#su-password', password);
await page.check('input[name=consent]');
await page.check('input[name=age_confirm]');
await shot(page, '01-signup-filled');
await page.click('form button[type=submit]');
await page.waitForLoadState();
page.url().includes('/confirm-email/') ? pass('sign-up goes to "confirm your email"') : fail(`sign-up landed on ${page.url()}`);

const link = await confirmLink(email);
if (!link) {
  fail(`no confirmation email for ${email} in ${MAIL_LOG} (is the app running with the console mail backend?)`);
} else {
  await page.goto(BASE + link);
  pass('confirmation link opens');
}

// Answer each step until results, whatever order the app uses.
for (let step = 0; step < 8 && !new URL(page.url()).pathname.startsWith('/results/'); step++) {
  const where = new URL(page.url()).pathname;
  await shot(page, `02-step-${step}-${where.split('/')[1] || 'home'}`);
  if (where.startsWith('/journey/')) {
    // Click the visible card, as a member would; the radio itself is hidden.
    await page.locator('label:has(input[name=journey_stage][value=been_here])').click();
  } else if (where.startsWith('/sector/')) {
    await page.locator('label:has(input[name=sectors])').first().click();
  } else if (where.startsWith('/resume/')) {
    await page.setInputFiles('#resume-input', RESUME);
    await page.click('#upload-btn');
    await page.waitForLoadState();
    continue;
  } else if (where.startsWith('/skills/')) {
    // keep the skills the app found
  } else if (where === '/confirm-email/') {
    fail('still on "confirm your email" after opening the link');
    break;
  } else {
    // An email-confirmed or welcome page: follow its main button.
    const next = page.locator('main a[href], main button[type=submit]').first();
    if (!(await next.count())) { fail(`stuck on ${where}`); break; }
    await next.click();
    await page.waitForLoadState();
    continue;
  }
  await page.locator('main form button[type=submit]').last().click();
  await page.waitForLoadState();
}
if (new URL(page.url()).pathname.startsWith('/results/')) {
  pass('new member reaches results');
  const cards = await page.locator('.career-match').count();
  // The sample resume is the blank BCN template, so few or no matches is normal; an empty page is not.
  if (cards) pass(`results show ${cards} match cards`);
  else if (/No matches above/.test(await page.locator('main').innerText())) note('no matches for the sample resume (expected for the blank template); the empty message shows');
  else fail('results page shows neither match cards nor the "no matches" message');
  await shot(page, '03-results');
} else {
  fail(`never reached results (stopped on ${page.url()})`);
}

// 3. Sign out, then sign back in.
await page.goto(BASE + '/profile/');
// Sign out is a POST button inside the menu; submit the form directly.
await Promise.all([page.waitForNavigation(), page.locator('form[action$="/logout/"]').first().evaluate((f) => f.submit())]);
await page.goto(BASE + '/login/');
await page.fill('#login-email', email);
await page.fill('#login-password', password);
await page.click('main form button[type=submit]');
await page.waitForLoadState();
new URL(page.url()).pathname.startsWith('/login/') ? fail('sign-in with the right password failed') : pass(`sign-in works (lands on ${new URL(page.url()).pathname})`);
const cache = (await page.goto(BASE + '/profile/')).headers()['cache-control'] || '';
cache.includes('no-store') ? pass('member pages send no-store') : fail(`profile Cache-Control is "${cache}"`);
await page.context().close();

// 4. Public resume check, no account.
{
  const p = await newPage();
  await p.goto(BASE + '/careers/resume-check/');
  await p.setInputFiles('#check-file', RESUME);
  await p.locator('main form button[type=submit]').click();
  await p.waitForLoadState();
  const text = await p.locator('main').innerText();
  /check|resume/i.test(text) ? pass('public resume check returns a result') : fail('public resume check showed nothing');
  await shot(p, '04-resume-check');
  await p.context().close();
}

// 5. Try to break it.
{
  const p = await newPage();
  await p.goto(BASE + '/signup/');
  await p.evaluate(() => document.querySelectorAll('[required],[minlength]').forEach((e) => { e.removeAttribute('required'); e.removeAttribute('minlength'); }));
  await p.click('form button[type=submit]');
  await p.waitForLoadState();
  (await p.locator('main').innerText()).includes('Type your name') ? pass('empty sign-up shows field errors') : fail('empty sign-up gave no errors');

  await p.goto(BASE + '/signup/');
  await p.fill('#su-name', 'Verify Tester');
  await p.fill('#su-email', email);
  await p.fill('#su-city', 'Calgary');
  await p.fill('#su-country', 'Canada');
  await p.fill('#su-password', password);
  await p.check('input[name=consent]');
  await p.check('input[name=age_confirm]');
  await p.click('form button[type=submit]');
  await p.waitForLoadState();
  const signedIn = await p.locator('form[action$="/logout/"]').count();
  signedIn ? fail('signing up with an existing email signed the person in') : pass('existing email at sign-up does not sign in');

  await p.goto(BASE + '/login/');
  for (let i = 0; i < 6; i++) {
    await p.fill('#login-email', email);
    await p.fill('#login-password', `wrong-${i}`);
    await p.click('main form button[type=submit]');
    await p.waitForLoadState();
  }
  note(`after 6 wrong passwords the sign-in page says: "${(await p.locator('main').innerText()).split('\n').find((l) => /try|wait|attempt|wrong|incorrect/i.test(l)) || '(no message found)'}"`);

  const fake = path.join(OUT, 'fake.pdf');
  fs.writeFileSync(fake, 'this is not a pdf');
  await p.goto(BASE + '/careers/resume-check/');
  await p.setInputFiles('#check-file', fake);
  await p.locator('main form button[type=submit]').click();
  await p.waitForLoadState();
  await shot(p, '05-fake-pdf');
  pass('fake PDF on the resume check gives a page, not a server error (see 05-fake-pdf.png)');

  for (const bad of ['/results/', '/profile/', '/network/', '/resume/']) {
    await p.context().clearCookies();
    await p.goto(BASE + bad);
    new URL(p.url()).pathname.startsWith('/login/') || new URL(p.url()).pathname === '/'
      ? pass(`${bad} sends a signed-out visitor to sign in`)
      : fail(`${bad} opened for a signed-out visitor (${p.url()})`);
  }
  await p.context().close();
}

// 6. Phone: the landing page and sign-up fit the screen.
{
  const p = await newPage({ ...devices['iPhone 13'] });
  for (const u of ['/', '/signup/', '/careers/resume-check/']) {
    await p.goto(BASE + u);
    const wide = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    wide ? fail(`${u} scrolls sideways on a phone`) : pass(`${u} fits a phone screen`);
    await shot(p, `06-phone${u.replaceAll('/', '-')}`);
  }
  await p.context().close();
}

await browser.close();
console.log(`\n${failures ? `${failures} FAILED` : 'All checks passed'}. Screenshots: ${OUT}`);
process.exit(failures ? 1 : 0);

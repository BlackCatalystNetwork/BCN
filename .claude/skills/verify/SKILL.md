---
name: verify
description: Click through the career app the way a member does and try to break it. Use after any change to app/bcn_career/ (before merging, on a local copy) and after a merge deploys (read-only on the live app), or when Banks says "verify", "check the app works", "click through it" or "/verify". The website has its own verify skill in BCN-website.
---

# Verify the career app

The tests check the code. This checks the pages: a real browser signs up, confirms the email,
answers each step, uploads a resume, reaches results, signs out and back in, uses the public
resume check, then tries to break things. It takes about two minutes.

## The rule that shapes everything here

**Never sign up, sign in, reset a password or trigger any email on the live app.** A live sign-up
makes a real member row (it lands in Banks's weekly member count and the admin's member list),
sends a confirmation email through ZeptoMail (paid credit) and, three days later, the "share your
experience" email. So:

- **Before merging:** run the full walk on a local copy. Email goes to the server log, the
  database is the local one, nothing leaves the machine.
- **After a deploy:** run the read-only walk on live. It loads pages, checks headers, and submits
  one thing: the public resume check, which needs no account, sends no email and never saves the
  file. Use `--no-upload` to skip even that.

Never point `walk_app.mjs` at live; it refuses any host but localhost. Don't add a test account
to live for this unless Banks asks for one.

## 1. Local walk (every change, before merging)

From the repo root (Python 3.13, Node 22, Playwright with Chromium):

```bash
cd app/bcn_career
python3 -m venv /tmp/venv && /tmp/venv/bin/pip install -q -r requirements.txt   # once
export DJANGO_DEBUG=True EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
/tmp/venv/bin/python manage.py migrate -v0 && /tmp/venv/bin/python manage.py seed_jobs
bash deploy/build_css.sh
/tmp/venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload > /tmp/bcn-app.log 2>&1 &
cd ../.. && node .claude/skills/verify/scripts/walk_app.mjs
```

`--mail-log` must be the file the server writes to (default `/tmp/bcn-app.log`): the script reads
the confirmation link from it. Stop the server when done (`pkill -f "runserver 127.0.0.1:8000"`).

What it checks, one PASS / FAIL / NOTE line each:
- every public page loads with one h1 and no console, script or server errors; unknown pages 404
- sign-up, the emailed confirmation link, journey, sectors, resume upload, skills, results
- sign out, sign in, `Cache-Control: no-store` on member pages
- the public resume check with the BCN resume template
- breaking: empty sign-up, sign-up with an existing email (must not sign in), six wrong
  passwords (must lock), a fake PDF, member pages opened while signed out
- phone width: no sideways scroll on the home page, sign-up and resume check

The sample resume is the blank BCN template, so "no matches above 50%" is expected (a NOTE, not a
FAIL). Screenshots go to `/tmp/verify-app/`.

## 2. Look, then break the part you changed

The script covers the main path. Then, for the screens your change touched, open them yourself
with Playwright and look at the screenshots (wait 1.5 s after load; pages fade in and colours read
washed out before that). Try what a rushed or confused member would do:
- double-click every submit button; press Back after a submit, then submit again
- very long or odd input (200 characters, emoji, accents, leading spaces, a pasted email with caps)
- the wrong file: a photo, a renamed PDF, an empty file, a large one
- a phone (`devices['iPhone 13']`), keyboard only (Tab and Enter), dark mode
- open the page signed out, and as a member who hasn't finished the earlier steps

## 3. Live walk (after the merge deploys)

```bash
node .claude/skills/verify/scripts/walk_live.mjs            # add --no-upload to skip the resume check
```

Desktop and phone: each public page loads with one h1, no console errors, no broken images, no
sideways scroll on phones; security headers; `/healthz/`; member pages ask a visitor to sign in;
the public resume check returns a result. Screenshots go to `/tmp/verify-live/`.

**From a cloud session the live hosts are blocked** (connect_rejected for
careers.blackcatalystnetwork.ca and blackcatalystnetwork.ca). Then either:
- ask Banks to allow both hosts in the cloud environment's network settings, or
- run it on Banks's Mac through Remote Control, or
- fall back to a Firecrawl scrape of each page (status and text only, no upload, no console
  check) and say in the report that the browser walk didn't run.

## 4. Report

Lead with the count ("41 checks, 2 failed"), then each FAIL in plain words with its screenshot,
then anything that looked wrong in the screenshots even though it passed. A FAIL caused by a
change made on purpose (a page renamed, a step added) means the script is out of date: fix the
script in the same PR. Don't re-run a walk that passed unless files changed since.

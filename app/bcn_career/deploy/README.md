# Putting the app on the live server

Target: a DigitalOcean Droplet in Toronto (Ubuntu 24.04, Basic Regular, 1 GB for the beta or 2 GB at launch, backups on, SSH key login), so member data stays in Canada. The same steps work on AWS Lightsail in Montréal.

How it runs:
- **gunicorn** runs the app as the `bcn` user, on `127.0.0.1:8000` only.
- **Caddy** sits in front. It gets and renews HTTPS certificates on its own, sends HTTP to HTTPS, adds HSTS, and serves CSS and images. Resumes in `media/` are never served.
- **Firewall:** only SSH and web traffic are open.
- **Code is read-only to the app** (`lock_code.sh`, run by `setup.sh` and `update.sh`): root owns the code, the deploy scripts and `.env`; the `bcn` user can change only the database and `media/`. Root runs `update.sh` and installs `bcn-career.cron` on every deploy, so an app that could edit them could take over the server.
- **Settings:** `.env` is written once on the server, with DEBUG off and a fresh secret key that never leaves the server. `DJANGO_BEHIND_PROXY=True` makes the login limits count the visitor's real address, not Caddy's.
- **Nightly jobs** (`bcn-career.cron`, times in UTC):
  - `backup.sh`: a copy of the database and resumes, kept 14 days in `/srv/bcn/backups`. Each copy is test-restored (opened, checked with SQLite's integrity check, members and resumes counted) and the result added to `/srv/bcn/backups/restore-tests.log`; a failed check emails info@. With `BACKUP_REMOTE` set it is also copied off the server (below).
  - `purge_old_resumes`: the 6-month resume retention rule.
  - `talent_reconfirm`: the 90-day check-ins.
  - `send_experience_emails`: the one-time "share your experience" email.
  - `send_member_count` (Mondays, 8 AM Alberta): emails `MEMBER_COUNT_EMAIL` (default info@) the number of members, new sign-ups and active members. Totals only.
  - Each runs through `run_job.sh`, which emails `ERROR_ALERT_EMAIL` (default: `SECURITY_ALERT_EMAIL`, info@) when a job fails. A job's output is in `journalctl -t bcn-<job name>`.
- **Logs:** access logs and errors go to the system journal. Read them with `journalctl -u bcn-career`.
- **Error emails:** a server error emails `ERROR_ALERT_EMAIL` through ZeptoMail, at most once per page and kind of error every 15 minutes and 20 an hour in all. The email names the form fields that were sent but never what was typed in them, and private links (password resets, share links) show as `[hidden]`.
- **Admin login:** `/admin/` asks for the password and a 6-digit code from an authenticator app (django-otp). An admin sign-in lasts 8 hours.
- **Browser protection:** every page sends a Content-Security-Policy that lets the browser run only this site's own scripts, styles and fonts (`core/middleware.py`). Fonts are in `static/fonts/`, so nothing loads from Google or a CDN.
- **Evidence:** each `update.sh` saves the launch check's output to `/srv/bcn/evidence/launch_check-<date>.txt`.
- **Database:** SQLite in WAL mode, so pages keep loading while someone saves or the backup runs. WAL keeps two extra files, `db.sqlite3-wal` and `db.sqlite3-shm`, beside the database. Never copy over them or delete them while the app runs, and open the live database as the `bcn` user only (`sudo -u bcn sqlite3 ...`); a file left owned by root stops the site saving.
- **Uptime monitor:** `https://careers.blackcatalystnetwork.ca/healthz/` answers `ok` when the app and its database are working. Point a free monitor at it (for example UptimeRobot, a 5-minute HTTP check with email alerts to info@).

## First setup
1. **DNS.** Where the blackcatalystnetwork.ca domain is managed, add an **A record**: name `careers` (or your chosen name), value the Droplet's IP address.
2. **Copy the app.** Run this from the folder that holds `bcn_career`, using the version from the GitHub repo, not the Mac's working copy:
   ```
   ssh root@IP mkdir -p /srv/bcn
   rsync -a --exclude .env --exclude 'db.sqlite3*' --exclude media --exclude __pycache__ --exclude .tailwind bcn_career/ root@IP:/srv/bcn/app/
   ```
   The server starts with a fresh, empty database. No member data or test accounts are copied from the Mac.
3. **Set up the server:**
   ```
   ssh root@IP bash /srv/bcn/app/deploy/setup.sh careers.blackcatalystnetwork.ca
   ```
4. **Create the admin login.** Use a new password from a password manager. Never paste it in chat.
   ```
   ssh -t root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py createsuperuser
   ```
5. **Set up the admin's 6-digit code.** Have your phone's authenticator app ready (Google Authenticator, Microsoft Authenticator or 1Password), then scan the QR code this prints:
   ```
   ssh -t root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py setup_admin_2fa <admin username>
   ```
   Lost or new phone: run it again with `--replace`.
6. **Check:**
   ```
   ssh root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py launch_check
   ```
   All checks should pass. Then open `https://careers.blackcatalystnetwork.ca` and run the beta-gate journey by hand.
7. **Email.** DigitalOcean blocks SMTP on every Droplet (support confirmed it won't lift the block), so the site sends through Zoho ZeptoMail's web API instead. Set it up like this:
   - Create a ZeptoMail account in the Canada region and verify blackcatalystnetwork.ca. That means adding the TXT/CNAME records it shows in Namecheap → Advanced DNS. Keep the existing Zoho Mail records.
   - Create a Mail Agent and copy its Send Mail token.
   - Add these lines to `/srv/bcn/app/.env` on the server, then run `systemctl restart bcn-career`:
     ```
     ZEPTOMAIL_TOKEN=<token>
     ZEPTOMAIL_API_URL=https://api.zeptomail.ca/v1.1/email
     ```
   Until then, emails only print to the server log (`journalctl -u bcn-career`).

## Updating later
**Automatic (Banks, 2026-12-13):** every merge into `main` that changes `app/bcn_career/` runs `.github/workflows/career-app.yml`. It runs the tests, and only if they pass it sends the code to the server, where `auto_deploy.sh` (installed as `/usr/local/sbin/bcn-deploy`) backs up the database to `/srv/bcn/backups/db-predeploy-<time>.sqlite3`, copies the code (never `.env`, `db.sqlite3*`, `media`), runs `update.sh`, then the launch check, then checks `/`, `/login/`, `/signup/`, `/privacy/`, `/terms/` and `/healthz/` answer 200. A failure stops at that step and emails info@; the GitHub run shows which step. "Run workflow" on the Actions tab deploys `main` again by hand. Deploys never overlap.
- **The login it uses:** a `bcndeploy` user whose only SSH key can run nothing but `bcn-deploy upload|status <commit>` (set up once with `setup_auto_deploy.sh`). The private key is the GitHub secret `CAREER_DEPLOY_SSH_KEY` in the `production` environment (Settings > Environments, deployment branches: `main` only) and nowhere else. Never store it as a repository secret: any pushed branch's workflow could read that. A deploy runs `update.sh` as root, so treat that key like a root key: if it ever leaks, delete `/home/bcndeploy/.ssh/authorized_keys` and make a new one.
- **What GitHub logs show:** step names, the launch check count and page codes only, because the repo is public. The full log is on the server in `/srv/bcn/deploys/<commit>.log` (last 5 kept).
- **Fallback:** the manual routine below still works.

**By hand:** copy the new code with the same `rsync` command, then run:
```
ssh root@IP bash /srv/bcn/app/deploy/update.sh
```
That builds the site's CSS (`deploy/build_css.sh`, which stops the update if it fails), installs packages, runs migrations, reloads the role list from `seed_jobs` (this overwrites any admin edits to those roles), re-scores saved reports against it, collects static files, restarts the app and runs the launch check.

**First update after the 2026-10-26 security review:** the admin page starts asking for a 6-digit code as soon as the update finishes, so run step 5 (`setup_admin_2fa`) straight after `update.sh`. Until then the admin page can't be opened; the app itself keeps working.

## Backups off the server
The nightly backups sit on the same Droplet as the data, so someone who got onto the server could delete both. To keep a copy elsewhere (Backblaze B2, free up to 10 GB):
1. **Bucket.** In Backblaze: Buckets → Create a Bucket, name `bcn-backups-<something random>`, Files **Private**, encryption on. Then Lifecycle Settings → custom rule: file name prefix empty, hide after **14** days, delete **1** day after hiding. That keeps the 14-day promise for deleted resumes.
2. **Key.** Application Keys → Add a New Application Key: name `bcn-server`, access to that bucket only, type **Write Only**. Copy the keyID and applicationKey once (Backblaze won't show the key again). A key that can't delete means someone who breaks into the server still can't wipe these copies.
3. **On the server** (as root):
   ```
   apt-get install -y rclone
   install -d -o bcn -g bcn -m 700 /srv/bcn/rclone
   sudo -u bcn RCLONE_CONFIG=/srv/bcn/rclone/rclone.conf rclone config
   ```
   In `rclone config` make two remotes: `b2bcn` (type b2, paste the keyID and key, everything else default), then `bcnsafe` (type crypt, remote `b2bcn:<bucket name>`, encrypt file names standard, let rclone generate both passwords). **Save the two crypt passwords in your password manager**: without them the copies can't be opened.
4. Add `BACKUP_REMOTE=bcnsafe:` to `/srv/bcn/app/.env`. Check it straight away with
   `sudo -u bcn /srv/bcn/app/deploy/run_job.sh backup /srv/bcn/app/deploy/backup.sh && tail -n 2 /srv/bcn/backups/restore-tests.log`:
   the last line should say "copied to bcnsafe:". After that the nightly backup does it on its own.

## Rebuilding on a new server (lockout plan, 2026-12-20)
If the Droplet is lost or DigitalOcean locks the account, the app comes back from GitHub (code) and Backblaze (data). The whole plan, with who holds what, is the Claude Doc "If DigitalOcean or Cloudflare locks us out" (link in project memory). Claude runs these steps through a Remote Control session; Banks only creates accounts and keys in the web dashboards and keeps the passwords.
1. **New server in Canada.** A DigitalOcean Droplet in TOR1 (same account if only the Droplet died), or AWS Lightsail in Montréal (ca-central-1) if DigitalOcean is the problem. Ubuntu 24.04, SSH key login. The privacy policy says member data stays in Canada, so never pick a region outside it.
2. **Point `careers.` at it.** Change the A record wherever the domain's DNS runs (Cloudflare now; Namecheap if Cloudflare is the problem).
3. **First setup steps 2 and 3** above (copy the app from GitHub, `setup.sh`). Skip steps 4 and 5: the admin login and its 6-digit code come back with the database.
4. **Restore the data.** In Backblaze make a key with **Read Only** access to the backup bucket (the server's own key can't read). Then run `bash /srv/bcn/app/deploy/restore.sh` as root. It asks for the bucket name, that key and the two crypt passwords, picks the newest night, puts the database, resumes and settings (`.env`, backed up since 2026-12-20) in place, runs migrations and the launch check. Anything already on the server is kept in `/srv/bcn/backups/replaced-<time>/`. Delete the read key afterwards.
5. **Off-server backups again.** Redo "Backups off the server" step 3 with a new Write Only key and the same two crypt passwords, so the new server's copies stay readable with what's in the password manager.
6. **Automatic deploys.** Run `setup_auto_deploy.sh`, then change `DEPLOY_HOST` and `DEPLOY_KNOWN_HOST` in `.github/workflows/career-app.yml` to the new server in a PR.
7. **Check** the pages and `/healthz/`, and move the uptime monitor if the address changed.

Tested 2026-12-20 on a fresh Ubuntu 24.04 machine (not a Droplet): `setup.sh`, a backup through an encrypted rclone remote, the old server wiped, a new `setup.sh`, then `restore.sh`. Accounts, resumes, the admin's 6-digit code, old passwords and already-emailed unsubscribe links all worked, and the launch check passed 20/20. Systemd, Caddy's HTTPS and the firewall were not part of that test.

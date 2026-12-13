#!/usr/bin/env bash
# Run as root after copying new code into /srv/bcn/app.
set -euo pipefail
cd /srv/bcn/app
chmod +x deploy/*.sh
# The code is root's and read-only to the app; only the database and resumes are the app's (lock_code.sh)
bash deploy/lock_code.sh /srv/bcn/app
# Automatic deploys (setup_auto_deploy.sh): keep the installed copy current. A rename, not an
# overwrite, because a deploy may be running the old copy right now.
if [ -f /usr/local/sbin/bcn-deploy ]; then
  install -o root -g root -m 755 deploy/auto_deploy.sh /usr/local/sbin/bcn-deploy.new
  mv -f /usr/local/sbin/bcn-deploy.new /usr/local/sbin/bcn-deploy
fi
# Build the site's CSS first, so a failed build stops the deploy before anything changes.
# The Tailwind CLI is kept in /srv/bcn/cache, so it downloads only once. The app user builds it
# into the cache, and root copies it in, because the app user can't write to the code.
sudo -u bcn TAILWIND_CACHE=/srv/bcn/cache/tailwind CSS_OUT=/srv/bcn/cache/app.css bash deploy/build_css.sh
install -o root -g bcn -m 640 /srv/bcn/cache/app.css static/css/app.css
sudo -u bcn /srv/bcn/venv/bin/pip install -q -r requirements.txt
sudo -u bcn /srv/bcn/venv/bin/python manage.py migrate --noinput
# Reload the role list (seed_jobs is the source of truth; it overwrites admin edits to seeded roles),
# then re-score saved reports so members see roles added since their last run.
sudo -u bcn /srv/bcn/venv/bin/python manage.py seed_jobs
sudo -u bcn /srv/bcn/venv/bin/python manage.py rescore_reports
# Hiring across Canada: load BCN's employer list (directory/data/employers.json.gz). Safe to re-run;
# never touches suggested companies, and a failure never blocks the deploy.
sudo -u bcn /srv/bcn/venv/bin/python manage.py import_directory || true
# Feed the employer "to check" queue from the outreach leads, when the leads
# file was copied up with the code. The import is safe to re-run (idempotent),
# and a missing file or a failed import never blocks the deploy.
for leads in ./alberta_leads.csv ./outreach/alberta_leads.csv; do
  if [ -f "$leads" ]; then
    sudo -u bcn /srv/bcn/venv/bin/python manage.py import_employer_leads "$leads" || true
    break
  fi
done
sudo -u bcn /srv/bcn/venv/bin/python manage.py collectstatic --noinput
# Scheduled jobs: reinstall so new ones (e.g. send_experience_emails) start without a fresh setup
cp deploy/bcn-career.cron /etc/cron.d/bcn-career && chmod 644 /etc/cron.d/bcn-career
systemctl restart bcn-career
# Dated proof of what the live server passed, kept beside the backups
mkdir -p /srv/bcn/evidence && chmod 700 /srv/bcn/evidence
sudo -u bcn /srv/bcn/venv/bin/python manage.py launch_check 2>&1 | tee "/srv/bcn/evidence/launch_check-$(date -u +%Y%m%d-%H%M).txt" || true
# Lists careers and source links that have died or moved since the last deploy (never blocks the deploy)
sudo -u bcn /srv/bcn/venv/bin/python manage.py check_links || true

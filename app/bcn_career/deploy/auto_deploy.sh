#!/usr/bin/env bash
# Automatic deploys from GitHub (Banks, 2026-12-13). Installed as /usr/local/sbin/bcn-deploy by
# setup_auto_deploy.sh; update.sh keeps that copy current. Runs as root.
#
# GitHub Actions (.github/workflows/career-app.yml) logs in as the `bcndeploy` user with a key that can
# only run this script (authorized_keys forces bcn-deploy-gate, which calls it through sudo). It can:
#   upload <commit>  read the app's code (a .tar.gz) from stdin, unpack it and start the deploy
#   status <commit>  print where that deploy is: "running <step>", "ok" or "failed <step>"
# The deploy itself (`run`) starts in the background with systemd-run, so a dropped connection never
# stops it halfway. It follows the manual routine: back up the database, copy the code (never .env,
# the database or its -wal/-shm files, resumes), run update.sh, the launch check, then check the pages.
# Anything that fails stops the deploy there and emails ERROR_ALERT_EMAIL (info@).
# What status prints ends up in GitHub's public logs, so it prints step names and counts only.
set -euo pipefail
umask 077
ROOT=${BCN_ROOT:-/srv/bcn}  # override only for local tests; sudo drops it
APP=$ROOT/app
PY=$ROOT/venv/bin/python
WORK=$ROOT/deploys
LOCK=${BCN_LOCK:-/run/bcn-deploy.lock}
SITE=${BCN_SITE:-https://careers.blackcatalystnetwork.ca}
MAX_BYTES=100000000

ACTION=${1:-}
SHA=${2:-}
if [[ ! "$SHA" =~ ^[0-9a-f]{40}$ ]] || [ $# -ne 2 ]; then
  echo "usage: upload|status <40-character commit>" >&2
  exit 2
fi
# Through sudo (the GitHub key) only upload and status; run is started by upload itself.
if [ -n "${SUDO_USER:-}" ] && [ "$ACTION" != upload ] && [ "$ACTION" != status ]; then
  echo "not allowed" >&2
  exit 2
fi
mkdir -p "$WORK"
chmod 700 "$WORK"
DIR=$WORK/$SHA
STATUS=$WORK/$SHA.status
SUMMARY=$WORK/$SHA.summary
LOG=$WORK/$SHA.log

case "$ACTION" in
upload)
  exec 9>"$LOCK"
  flock -n 9 || { echo "busy: another deploy is running"; exit 75; }
  rm -rf "$DIR" "$DIR.tgz"
  mkdir "$DIR"
  head -c "$MAX_BYTES" >"$DIR.tgz"
  [ "$(stat -c %s "$DIR.tgz")" -lt "$MAX_BYTES" ] || { echo "upload too big"; exit 1; }
  tar -xzf "$DIR.tgz" -C "$DIR" --no-same-owner --no-same-permissions
  rm -f "$DIR.tgz"
  [ -f "$DIR/manage.py" ] && [ -f "$DIR/deploy/update.sh" ] || { echo "upload is not the career app"; exit 1; }
  echo "running start" >"$STATUS"
  : >"$SUMMARY"
  flock -u 9
  systemd-run --quiet --collect --unit="bcn-deploy-${SHA:0:12}-$(date -u +%s)" \
    /usr/local/sbin/bcn-deploy run "$SHA"
  echo "started"
  ;;

status)
  if [ ! -f "$STATUS" ]; then echo "unknown"; exit 0; fi
  cat "$SUMMARY" 2>/dev/null || true
  cat "$STATUS"
  ;;

run)
  [ -d "$DIR" ] || exit 1
  exec 9>"$LOCK"
  flock -w 300 9
  exec >"$LOG" 2>&1
  : >"$SUMMARY"
  STEP=start
  note() { echo "$1" | tee -a "$SUMMARY"; }
  step() { STEP=$1; echo "running $STEP" >"$STATUS"; echo "== $(date -u +%H:%M:%S) $STEP"; }
  failed() {
    local code=$?
    echo "failed $STEP" >"$STATUS"
    note "Stopped at: $STEP"
    tail -n 40 "$LOG" | (cd "$APP" && sudo -u bcn "$PY" manage.py job_failed "deploy ($STEP)" "$code") || true
    exit "$code"
  }
  trap failed ERR

  step "backup the database"
  STAMP=$(date -u +%Y%m%d-%H%M%S)
  BACKUP=$ROOT/backups/db-predeploy-$STAMP.sqlite3
  sudo -u bcn sqlite3 "$APP/db.sqlite3" ".backup '$BACKUP'"
  [ "$(sudo -u bcn sqlite3 "$BACKUP" 'PRAGMA quick_check;')" = ok ]
  note "Database backed up"

  step "copy the code"
  rsync -a --exclude .env --exclude 'db.sqlite3*' --exclude media --exclude __pycache__ \
    --exclude staticfiles --exclude .tailwind "$DIR/" "$APP/"
  note "Code copied"

  step "update.sh (CSS, packages, migrations, roles, restart)"
  bash "$APP/deploy/update.sh"
  note "update.sh finished"

  step "launch check"
  cd "$APP"
  RESULT=$(sudo -u bcn "$PY" manage.py launch_check | tail -n 1) || { note "Launch check: $RESULT"; false; }
  note "Launch check: $RESULT"

  step "page check"
  for path in / /login/ /signup/ /privacy/ /terms/ /healthz/; do
    code=000
    for _ in 1 2 3 4 5 6; do
      code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$SITE$path" || true)
      [ "$code" = 200 ] && break
      sleep 5
    done
    note "$path $code"
    [ "$code" = 200 ]
  done

  trap - ERR
  echo ok >"$STATUS"
  # Keep the last 5 deploys' files; the predeploy backups go after 14 days with the nightly ones.
  ls -1dt "$WORK"/*/ 2>/dev/null | tail -n +6 | while read -r old; do
    old=${old%/}; rm -rf "$old" "$old.status" "$old.summary" "$old.log"
  done
  ;;

*)
  echo "usage: upload|status <40-character commit>" >&2
  exit 2
  ;;
esac

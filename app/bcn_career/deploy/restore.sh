#!/usr/bin/env bash
# Puts one night's off-server backup (Backblaze B2, encrypted) onto this server: the database,
# the resumes and the settings. For a rebuilt server after a lockout or a lost Droplet
# (lockout plan, 2026-12-20). Run as root, after setup.sh, on the new server:
#   bash /srv/bcn/app/deploy/restore.sh            the newest night
#   bash /srv/bcn/app/deploy/restore.sh 20261219   a given night
# The server's own B2 key can only upload, so this needs a READ key for the bucket and the two
# crypt passwords from the password manager. It asks for them (typing is hidden) unless
# BCN_RESTORE_RCLONE_CONFIG names an rclone config that already has a "bcnrestore:" remote.
# Nothing already on the server is deleted: what it replaces goes to /srv/bcn/backups/replaced-<time>/.
set -euo pipefail
umask 077
APP=${BCN_APP:-/srv/bcn/app}
PY=${BCN_PYTHON:-/srv/bcn/venv/bin/python}
BACKUPS=${BCN_BACKUPS:-/srv/bcn/backups}
[ -f "$APP/manage.py" ] || { echo "Set up the server first (deploy/README.md, First setup)"; exit 1; }
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
export RCLONE_CONFIG=${BCN_RESTORE_RCLONE_CONFIG:-$WORK/rclone.conf}

if ! rclone listremotes 2>/dev/null | grep -qx 'bcnrestore:'; then
  read -rp  'Backblaze bucket name: ' BUCKET
  read -rp  'Read key, keyID: ' KEYID
  read -rsp 'Read key, applicationKey: ' APPKEY; echo
  read -rsp 'Crypt password: ' P1; echo
  read -rsp 'Crypt password2 (salt): ' P2; echo
  rclone config create b2read b2 account "$KEYID" key "$APPKEY" >/dev/null
  rclone config create bcnrestore crypt remote "b2read:$BUCKET" filename_encryption standard \
    password "$P1" password2 "$P2" --obscure >/dev/null
fi

STAMP=${1:-$(rclone lsf --dirs-only bcnrestore: | tr -d / | grep -E '^[0-9]{8}$' | sort | tail -n 1)}
[ -n "$STAMP" ] || { echo "No backups found. Check the bucket name, the read key and both crypt passwords."; exit 1; }
echo "Restoring the backup of $STAMP"
rclone copy "bcnrestore:$STAMP/" "$WORK/$STAMP/"
DB="$WORK/$STAMP/db-$STAMP.sqlite3"
MEDIA="$WORK/$STAMP/media-$STAMP.tar.gz"
ENVFILE="$WORK/$STAMP/env-$STAMP"
[ -f "$DB" ] && [ -f "$MEDIA" ] || { echo "The $STAMP backup is missing its database or resumes."; exit 1; }
CHECK=$(sqlite3 "$DB" 'PRAGMA integrity_check;')
[ "$CHECK" = "ok" ] || { echo "The $STAMP database failed its integrity check: $CHECK"; exit 1; }
tar -tzf "$MEDIA" >/dev/null

has_systemd() { [ -d /run/systemd/system ]; }
has_systemd && systemctl stop bcn-career

# Keep whatever this server had, then put the backup in place
ASIDE="$BACKUPS/replaced-$(date -u +%Y%m%d-%H%M%S)"
mkdir -p "$ASIDE"
for f in db.sqlite3 db.sqlite3-wal db.sqlite3-shm media .env; do
  [ -e "$APP/$f" ] && mv "$APP/$f" "$ASIDE/"
done
install -o bcn -g bcn -m 600 "$DB" "$APP/db.sqlite3"
tar -xzf "$MEDIA" -C "$APP"
chown -R bcn:bcn "$APP/media"
if [ -f "$ENVFILE" ]; then
  install -o root -g bcn -m 640 "$ENVFILE" "$APP/.env"
else
  # Older backups have no settings: keep this server's fresh ones (new secret key, so links
  # emailed before the rebuild stop working; nothing else changes).
  install -o root -g bcn -m 640 "$ASIDE/.env" "$APP/.env"
  echo "This backup has no settings; kept the new server's .env. Re-add ZEPTOMAIL_TOKEN and BACKUP_REMOTE."
fi
bash "$APP/deploy/lock_code.sh" "$APP"

# The code may be newer than the backup
cd "$APP"
sudo -u bcn "$PY" manage.py migrate --noinput
has_systemd && systemctl start bcn-career
MEMBERS=$(sudo -u bcn sqlite3 "$APP/db.sqlite3" 'SELECT COUNT(*) FROM auth_user;')
RESUMES=$(find "$APP/media/resumes" -type f 2>/dev/null | wc -l)
echo "$(date -u +%FT%TZ) restored $STAMP: $MEMBERS accounts, $RESUMES resume files; replaced files kept in $ASIDE" \
  | tee -a "$BACKUPS/restore-tests.log"
sudo -u bcn "$PY" manage.py launch_check || true

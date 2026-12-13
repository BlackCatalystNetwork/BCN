#!/usr/bin/env bash
# One-time setup for automatic deploys from GitHub (Banks, 2026-12-13). Run as root on the server,
# from a folder holding this file and auto_deploy.sh (the app's deploy/ folder, or a copy of the two):
#   bash setup_auto_deploy.sh '<the deploy key's public line, ssh-ed25519 ...>'
# Safe to re-run (it replaces the key). It makes:
#   - a `bcndeploy` user with no password, whose only SSH key can run nothing but bcn-deploy-gate
#   - /usr/local/sbin/bcn-deploy (auto_deploy.sh) and a sudo rule that lets bcndeploy run only that
# The matching private key lives only in GitHub (Settings > Secrets > CAREER_DEPLOY_SSH_KEY).
# Note: a deploy runs the uploaded code's update.sh as root, so that key can change the server.
# Keep it only in GitHub, and remove it here (delete /home/bcndeploy/.ssh/authorized_keys) if it leaks.
set -euo pipefail
PUBKEY=${1:?Give the public line of the deploy key, ssh-ed25519 ...}
[[ "$PUBKEY" =~ ^ssh-ed25519\ [A-Za-z0-9+/=]+(\ [A-Za-z0-9._@-]+)?$ ]] || { echo "Not an ed25519 public key line"; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)

command -v rsync >/dev/null && command -v sqlite3 >/dev/null && command -v curl >/dev/null \
  || DEBIAN_FRONTEND=noninteractive apt-get install -y rsync sqlite3 curl

id bcndeploy >/dev/null 2>&1 || useradd --create-home --home-dir /home/bcndeploy --shell /bin/sh bcndeploy
passwd -l bcndeploy >/dev/null

install -o root -g root -m 755 "$HERE/auto_deploy.sh" /usr/local/sbin/bcn-deploy
cat >/usr/local/sbin/bcn-deploy-gate <<'EOF'
#!/bin/sh
# Forced command for the GitHub deploy key: passes "upload <commit>" or "status <commit>" to bcn-deploy,
# which refuses anything else.
set -f
exec sudo -n /usr/local/sbin/bcn-deploy $SSH_ORIGINAL_COMMAND
EOF
chown root:root /usr/local/sbin/bcn-deploy-gate
chmod 755 /usr/local/sbin/bcn-deploy-gate

echo 'bcndeploy ALL=(root) NOPASSWD: /usr/local/sbin/bcn-deploy' >/etc/sudoers.d/bcn-deploy.tmp
chmod 440 /etc/sudoers.d/bcn-deploy.tmp
visudo -cf /etc/sudoers.d/bcn-deploy.tmp >/dev/null
mv /etc/sudoers.d/bcn-deploy.tmp /etc/sudoers.d/bcn-deploy

install -d -o bcndeploy -g bcndeploy -m 700 /home/bcndeploy/.ssh
echo "command=\"/usr/local/sbin/bcn-deploy-gate\",restrict $PUBKEY" >/home/bcndeploy/.ssh/authorized_keys
chown bcndeploy:bcndeploy /home/bcndeploy/.ssh/authorized_keys
chmod 600 /home/bcndeploy/.ssh/authorized_keys

# If SSH only lets listed users in, add bcndeploy
if sshd -T 2>/dev/null | grep -qi '^allowusers '; then
  echo "Note: sshd has AllowUsers set; add bcndeploy to it."
fi
echo "Automatic deploys set up. Server key line for the workflow's known_hosts:"
ssh-keyscan -t ed25519 localhost 2>/dev/null | sed 's/^localhost //'

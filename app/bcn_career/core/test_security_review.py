"""Fixes from the attacker's-eye security review (2026-10-26)."""
import logging
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from io import StringIO
from pathlib import Path
from unittest import skipUnless
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.test import RequestFactory, TestCase, override_settings
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from . import ops, signup_guard
from .email_backend import _addresses
from .launch import run_checks
from .middleware import CONTENT_SECURITY_POLICY
from .models import Profile

PASSWORD = 'Longpass123!'
SIGNUP = {'name': 'Ada Obi', 'email': 'ada@example.com', 'city': 'Calgary', 'country': 'Canada',
          'password': PASSWORD, 'consent': 'on', 'age_confirm': 'on'}


class SignupEmailTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_several_addresses_in_one_box_are_refused(self):
        for email in ['me@x.com,stranger@y.com', 'me@x.com;b@y.com', 'me@x.com b@y.com', 'Ada <a@x.com>', 'a@x']:
            r = self.client.post('/signup/', dict(SIGNUP, email=email))
            self.assertEqual(r.status_code, 200, email)
            self.assertFalse(User.objects.exists(), email)
        self.assertEqual(mail.outbox, [])

    def test_names_cannot_carry_web_addresses(self):
        for name in ['Win cash at prize.com', 'www.example Ada', 'https://x.ca', 'Ada ' + 'x' * 100]:
            r = self.client.post('/signup/', dict(SIGNUP, name=name))
            self.assertEqual(r.status_code, 200, name)
        self.assertFalse(User.objects.exists())
        # Real names, accents and initials are fine
        r = self.client.post('/signup/', dict(SIGNUP, name="Ọlá J.R. N'Diaye-Ẹ̀kọ́"))
        self.assertEqual(r.status_code, 302)

    def test_profile_name_edit_has_the_same_rule(self):
        u = User.objects.create_user('a@x.ca', 'a@x.ca', PASSWORD, first_name='Ada')
        Profile.objects.create(user=u, city='Calgary', country='Canada')
        self.client.force_login(u)
        r = self.client.post('/profile/', {'section': 'account', 'first_name': 'Ada', 'last_name': 'visit bit.ly',
                                           'city': 'Calgary', 'country': 'Canada'})
        self.assertContains(r, "can&#x27;t include a web or email address")
        u.refresh_from_db()
        self.assertEqual(u.last_name, '')

    def test_mail_sender_refuses_an_entry_with_several_addresses(self):
        self.assertEqual(len(_addresses(['a@x.com', 'B <b@y.com>'])), 2)
        with self.assertRaises(ValueError):
            _addresses(['me@x.com,stranger@y.com'])

    def test_site_wide_hourly_cap_on_confirmation_emails(self):
        with patch.object(signup_guard, 'SIGNUP_EMAILS_PER_HOUR', 2), \
                patch('core.views.SIGNUPS_PER_IP_PER_HOUR', 99):
            for i in range(4):
                self.client.post('/signup/', dict(SIGNUP, email=f'm{i}@example.com'))
                self.client.logout()
        self.assertEqual(User.objects.count(), 4)  # sign-ups still work
        confirmations = [m for m in mail.outbox if 'Confirm your email' in m.subject]
        alerts = [m for m in mail.outbox if 'paused' in m.subject]
        self.assertEqual(len(confirmations), 2)
        self.assertEqual(len(alerts), 1)  # one alert, not one per sign-up

    def test_checking_which_emails_are_members_is_limited(self):
        # Someone else's account: the prober doesn't know its password (the owner's own second tap signs in)
        User.objects.create_user('taken@example.com', 'taken@example.com', 'Owners-own-pass-7')
        for _ in range(10):
            self.assertContains(self.client.post('/signup/', dict(SIGNUP, email='taken@example.com')),
                                'already exists')
        self.assertContains(self.client.post('/signup/', dict(SIGNUP, email='taken@example.com')),
                            'Too many tries')


@override_settings(ADMINS=[('BCN', 'alerts@x.ca')], DEBUG=False)
class ErrorEmailFloodTests(TestCase):
    def setUp(self):
        cache.clear()

    def record(self, path):
        try:
            raise ValueError('boom')
        except ValueError:
            exc_info = sys.exc_info()
        rec = logging.LogRecord('django.request', logging.ERROR, __file__, 1,
                                f'Internal Server Error: {path}', (), exc_info)
        request = RequestFactory().get(path)
        rec.request = request
        rec.status_code = 500
        return rec

    def test_changing_addresses_of_one_page_count_as_one_error(self):
        sent = [ops.one_alert_per_gap(self.record(f'/results/bcn-token{i}/')) for i in range(5)]
        self.assertEqual(sent, [True, False, False, False, False])

    def test_same_page_found_by_view_name(self):
        from django.urls import resolve
        a, b = self.record('/network/1/'), self.record('/network/2/')
        a.request.resolver_match = resolve('/network/1/')
        b.request.resolver_match = resolve('/network/2/')
        self.assertTrue(ops.one_alert_per_gap(a))
        self.assertFalse(ops.one_alert_per_gap(b))

    def test_hourly_cap_across_all_errors(self):
        sent = [ops.one_alert_per_gap(self.record(f'/page{chr(97 + i % 26)}{"x" * (i // 26)}/'))
                for i in range(30)]
        self.assertEqual(sum(sent), ops.ALERTS_PER_HOUR)

    def test_reset_and_share_tokens_are_hidden(self):
        ops.TokenSafeAdminEmailHandler().emit(self.record('/reset/MQ/c2a-9f8e7d6c5b4a/'))
        self.assertEqual(len(mail.outbox), 1)
        email = mail.outbox[0]
        self.assertNotIn('c2a-9f8e7d6c5b4a', email.subject + email.body)
        self.assertIn('/reset/MQ/[hidden]', email.body)
        self.assertEqual(ops.hide_tokens('/results/add-skills/ /results/bcn-abc/ /talent/intro/tok/yes/'),
                         '/results/add-skills/ /results/[hidden]/ /talent/intro/[hidden]/yes/')

    def test_live_settings_use_the_token_safe_handler(self):
        self.assertEqual(settings.LOGGING['handlers']['mail_admins']['class'], 'core.ops.TokenSafeAdminEmailHandler')


@override_settings(ADMIN_2FA_REQUIRED=True)
class AdminTwoFactorTests(TestCase):
    def setUp(self):
        cache.clear()
        self.boss = User.objects.create_superuser('boss', 'boss@x.ca', PASSWORD)

    def device(self):
        return TOTPDevice.objects.create(user=self.boss, name='Authenticator app', confirmed=True)

    def login(self, token='', ip='10.0.0.1'):
        return self.client.post('/admin/login/', {'username': 'boss', 'password': PASSWORD, 'otp_token': token,
                                                  'next': '/admin/'}, REMOTE_ADDR=ip)

    def test_password_alone_is_not_enough(self):
        self.device()
        r = self.login()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get('/admin/').status_code, 302)

    @override_settings(OTP_TOTP_THROTTLE_FACTOR=0)  # django-otp otherwise pauses a second after a wrong code
    def test_wrong_code_refused_right_code_signs_in_for_8_hours(self):
        device = self.device()
        self.assertEqual(self.login('000000' if totp(device.bin_key) != 0 else '111111').status_code, 200)
        r = self.login(f'{totp(device.bin_key):06d}')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.session.get_expiry_age(), 8 * 60 * 60)

    def test_member_login_session_cannot_open_the_admin(self):
        self.device()
        r = self.client.post('/login/', {'email': 'boss@x.ca', 'password': PASSWORD})
        self.assertEqual(r.status_code, 302)  # the app itself still works for an admin
        self.assertEqual(self.client.get('/admin/').status_code, 302)  # the admin wants the code

    def test_login_page_asks_for_the_code(self):
        self.assertContains(self.client.get('/admin/login/'), '6-digit code')

    def test_setup_command(self):
        out = StringIO()
        call_command('setup_admin_2fa', 'boss', stdout=out)
        self.assertIn('Or type this key in by hand', out.getvalue())
        self.assertEqual(TOTPDevice.objects.filter(user=self.boss).count(), 1)
        with self.assertRaises(CommandError):
            call_command('setup_admin_2fa', 'boss', stdout=StringIO())
        old = TOTPDevice.objects.get(user=self.boss).key
        call_command('setup_admin_2fa', 'boss', '--replace', stdout=StringIO())
        self.assertNotEqual(TOTPDevice.objects.get(user=self.boss).key, old)
        with self.assertRaises(CommandError):
            call_command('setup_admin_2fa', 'nobody', stdout=StringIO())

    def test_launch_check_lists_admins_without_a_code(self):
        checks = {name: (ok, ev) for ok, name, ev in run_checks()}
        ok, evidence = checks['Every admin has an authenticator app set up (manage.py setup_admin_2fa)']
        self.assertFalse(ok)
        self.assertIn('boss', evidence)
        self.device()
        checks = {name: ok for ok, name, _ in run_checks()}
        self.assertTrue(checks['Every admin has an authenticator app set up (manage.py setup_admin_2fa)'])
        self.assertTrue(checks['Admins must type a 6-digit code (2FA)'])


class LockoutMisuseTests(TestCase):
    """Five wrong passwords from one network no longer lock the owner out everywhere."""

    def setUp(self):
        cache.clear()

    def test_member_can_still_sign_in_from_another_network(self):
        u = User.objects.create_user('a@x.ca', 'a@x.ca', PASSWORD)
        Profile.objects.create(user=u)
        for _ in range(6):
            self.client.post('/login/', {'email': 'a@x.ca', 'password': 'wrong'}, REMOTE_ADDR='10.0.0.66')
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': PASSWORD}, REMOTE_ADDR='10.0.0.66')
        self.assertEqual(r.status_code, 429)
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': PASSWORD}, REMOTE_ADDR='10.0.0.7')
        self.assertEqual(r.status_code, 302)

    def test_admin_can_still_sign_in_from_another_network(self):
        User.objects.create_superuser('boss', 'boss@x.ca', PASSWORD)
        for _ in range(6):
            self.client.post('/admin/login/', {'username': 'boss', 'password': 'wrong'}, REMOTE_ADDR='10.0.0.66')
        self.assertEqual(len(mail.outbox), 1)  # one alert
        r = self.client.post('/admin/login/', {'username': 'boss', 'password': PASSWORD, 'next': '/admin/'},
                             REMOTE_ADDR='10.0.0.7')
        self.assertEqual(r.status_code, 302)

    def test_one_username_from_many_networks_still_locks(self):
        User.objects.create_superuser('boss', 'boss@x.ca', PASSWORD)
        for i in range(20):
            self.client.post('/admin/login/', {'username': 'boss', 'password': 'wrong'}, REMOTE_ADDR=f'10.1.0.{i}')
        r = self.client.post('/admin/login/', {'username': 'boss', 'password': PASSWORD}, REMOTE_ADDR='10.0.0.7')
        self.assertEqual(r.status_code, 429)


class ContentSecurityPolicyTests(TestCase):
    def test_every_page_sends_it(self):
        for path in ['/', '/login/', '/signup/', '/privacy/', '/admin/login/', '/careers/emerging/']:
            r = self.client.get(path)
            self.assertEqual(r['Content-Security-Policy'], CONTENT_SECURITY_POLICY, path)
        self.assertIn("script-src 'self'", CONTENT_SECURITY_POLICY)
        self.assertNotIn('unsafe-inline', CONTENT_SECURITY_POLICY)

    def test_no_template_has_inline_script_style_or_handlers(self):
        """The policy blocks these, so they would silently stop working."""
        roots = [Path(settings.BASE_DIR, 'templates'), Path(settings.BASE_DIR, 'talent', 'templates')]
        inline_script = re.compile(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/(ld\+)?json")[^>]*>')
        bad = []
        for root in roots:
            for f in root.rglob('*.html'):
                text = f.read_text(encoding='utf-8')
                for pattern in (inline_script, re.compile(r'<style'), re.compile(r'\sstyle="'),
                                re.compile(r'\son[a-z]+="'), re.compile(r'javascript:')):
                    if pattern.search(text):
                        bad.append(f'{f.relative_to(settings.BASE_DIR)}: {pattern.pattern}')
        self.assertEqual(bad, [])

    def test_nothing_loads_from_other_sites(self):
        base = Path(settings.BASE_DIR, 'templates', 'base.html').read_text(encoding='utf-8')
        self.assertNotIn('fonts.googleapis.com', base)
        self.assertNotIn('cdn.tailwindcss.com', base)
        css = Path(settings.BASE_DIR, 'static', 'css', 'input.css').read_text(encoding='utf-8')
        for font in re.findall(r"url\('\.\./fonts/([^']+)'\)", css):
            self.assertTrue(Path(settings.BASE_DIR, 'static', 'fonts', font).is_file(), font)


class DirectoryScrapingTests(TestCase):
    def setUp(self):
        cache.clear()
        self.me = User.objects.create_user('a@x.ca', 'a@x.ca', PASSWORD)
        Profile.objects.create(user=self.me, target_sectors=['finance'])
        other = User.objects.create_user('b@x.ca', 'b@x.ca', PASSWORD, first_name='Bola')
        Profile.objects.create(user=other, target_sectors=['finance'], show_in_directory=True)
        self.other = other
        self.client.force_login(self.me)

    def test_profile_views_are_capped_per_hour(self):
        with patch('core.views.DIRECTORY_VIEWS_PER_HOUR', 3):
            codes = [self.client.get(f'/network/{self.other.id}/').status_code for _ in range(3)]
            self.assertEqual(codes, [200, 200, 200])
            r = self.client.get('/network/')
            self.assertEqual(r.status_code, 429)
            self.assertContains(r, 'come back in an hour', status_code=429)


class ApiErrorTests(TestCase):
    def test_job_bank_failure_hides_the_raw_error(self):
        u = User.objects.create_user('m@x.ca', 'm@x.ca', PASSWORD)
        self.client.force_login(u)
        with patch('core.views.jb_search', side_effect=RuntimeError('HTTPSConnectionPool secret detail')):
            r = self.client.get('/api/jobs/?q=nurse')
        self.assertEqual(r.status_code, 502)
        self.assertNotIn('secret detail', r.content.decode())


class LaunchCheckLockTests(TestCase):
    def test_writable_code_and_shared_emails_are_flagged(self):
        User.objects.create_user('a@x.ca,b@y.ca', 'a@x.ca,b@y.ca', PASSWORD)
        checks = {name: (ok, ev) for ok, name, ev in run_checks()}
        ok, evidence = checks['The app cannot change its own code or deploy scripts (deploy/lock_code.sh)']
        self.assertEqual(ok, not os.access(Path(settings.BASE_DIR, 'deploy', 'update.sh'), os.W_OK))
        self.assertFalse(checks['Every member email is one valid address'][0])


@skipUnless(shutil.which('sqlite3'), 'needs the sqlite3 command, as on the server')
class BackupRestoreTestTests(TestCase):
    def run_backup(self, app, dest):
        env = dict(os.environ, BCN_APP=str(app), BCN_BACKUPS=str(dest))
        return subprocess.run(['bash', str(Path(settings.BASE_DIR, 'deploy', 'backup.sh'))],
                              env=env, capture_output=True, text=True, timeout=60)

    def test_good_copy_passes_and_broken_database_fails(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / 'app' / 'media' / 'resumes').mkdir(parents=True)
        (tmp / 'app' / 'media' / 'resumes' / 'a.pdf').write_bytes(b'%PDF')
        db = sqlite3.connect(tmp / 'app' / 'db.sqlite3')
        db.execute('CREATE TABLE auth_user (id INTEGER)')
        db.execute('INSERT INTO auth_user VALUES (1)')
        db.commit()
        db.close()
        result = self.run_backup(tmp / 'app', tmp / 'backups')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('restore test passed', (tmp / 'backups' / 'restore-tests.log').read_text())
        self.assertIn('1 accounts', result.stdout)
        self.assertIn('1 resume files', result.stdout)
        (tmp / 'app' / 'db.sqlite3').write_bytes(b'not a database')
        self.assertNotEqual(self.run_backup(tmp / 'app', tmp / 'backups').returncode, 0)

    def test_off_server_copy_never_lists_the_bucket_and_a_failed_upload_fails_the_job(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / 'app' / 'media').mkdir(parents=True)
        sqlite3.connect(tmp / 'app' / 'db.sqlite3').execute('CREATE TABLE auth_user (id INTEGER)').connection.close()
        (tmp / 'app' / '.env').write_text('BACKUP_REMOTE=bcnsafe:\n')
        bin_dir = tmp / 'bin'
        bin_dir.mkdir()
        fake = bin_dir / 'rclone'
        fake.write_text(f'#!/bin/sh\necho "$RCLONE_CONFIG $*" >> {tmp}/calls\nexit ${{FAKE_RCLONE_EXIT:-0}}\n')
        fake.chmod(0o755)
        os.environ['PATH'] = f'{bin_dir}:{os.environ["PATH"]}'
        self.addCleanup(os.environ.__setitem__, 'PATH', os.environ['PATH'].split(':', 1)[1])
        result = self.run_backup(tmp / 'app', tmp / 'backups')
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = (tmp / 'calls').read_text().splitlines()
        self.assertEqual(len(calls), 3)  # database, resumes, settings
        for call in calls:
            self.assertRegex(call, r'^/srv/bcn/rclone/rclone.conf copy(to)? --no-check-dest ')
            self.assertIn(' bcnsafe:/', call)
        self.assertIn('/env-', calls[2])
        self.assertIn('copied to bcnsafe:', (tmp / 'backups' / 'restore-tests.log').read_text())

        os.environ['FAKE_RCLONE_EXIT'] = '1'
        self.addCleanup(os.environ.pop, 'FAKE_RCLONE_EXIT', None)
        (tmp / 'backups' / 'restore-tests.log').unlink()
        self.assertNotEqual(self.run_backup(tmp / 'app', tmp / 'backups').returncode, 0)
        self.assertNotIn('copied to', (tmp / 'backups' / 'restore-tests.log').read_text())

"""The weekly member count email (core/member_count.py, Banks 2026-12-23)."""
from datetime import timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .models import GapReport, Profile, SkillProfile


@override_settings(MEMBER_COUNT_EMAIL='info@blackcatalystnetwork.ca')
class MemberCountTests(TestCase):
    def member(self, email, joined_days_ago, login_days_ago=None, confirmed=True):
        now = timezone.now()
        u = User.objects.create_user(email, email, 'Longpass123!')
        User.objects.filter(pk=u.pk).update(
            date_joined=now - timedelta(days=joined_days_ago),
            last_login=None if login_days_ago is None else now - timedelta(days=login_days_ago))
        Profile.objects.create(user=u, email_confirmed_at=now if confirmed else None)
        return u

    def setUp(self):
        self.member('new@x.ca', 2, 2)                     # new and signed in this week
        self.member('month@x.ca', 20, confirmed=False)    # new this month, idle this week
        old = self.member('old@x.ca', 200, 100)           # old, but got a report this week
        sp = SkillProfile.objects.create(user=old, source='manual', extracted_skills=['Excel'])
        GapReport.objects.create(user=old, skill_profile=sp, results=[])
        self.member('idle@x.ca', 300, 90)                 # old and idle
        User.objects.create_superuser('admin', 'admin@x.ca', 'Longpass123!')  # never counted

    def test_counts_and_email(self):
        call_command('send_member_count', stdout=StringIO())
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['info@blackcatalystnetwork.ca'])
        for line in ['Members in total: 4 (3 confirmed their email)', 'New this week: 1',
                     'New in the last 30 days: 2', 'Active this week: 2 (',
                     'Active in the last 30 days: 3', 'Signed in this week: 1',
                     'Came back this week: 1', 'Not active in the last 30 days: 1']:
            self.assertIn(line, msg.body)
        for email in ['new@x.ca', 'month@x.ca', 'old@x.ca', 'idle@x.ca', 'admin@x.ca']:
            self.assertNotIn(email, msg.body)  # totals only

    @override_settings(MEMBER_COUNT_EMAIL='')
    def test_off_when_no_address(self):
        call_command('send_member_count', stdout=StringIO())
        self.assertEqual(len(mail.outbox), 0)


class MembersAdminExportTests(TestCase):
    def test_csv_lists_members_oldest_first(self):
        from django.contrib.admin.sites import site
        from .admin import export_members_csv
        old = User.objects.create_user('old@x.ca', 'old@x.ca', 'Longpass123!', first_name='Ola')
        User.objects.filter(pk=old.pk).update(date_joined=timezone.now() - timedelta(days=200))
        Profile.objects.create(user=old)
        User.objects.create_user('new@x.ca', 'new@x.ca', 'Longpass123!', first_name='=cmd')
        resp = export_members_csv(site._registry[User], None, User.objects.all())
        rows = resp.content.decode().splitlines()
        self.assertTrue(rows[0].startswith('email,first_name,last_name,signed_up'))
        self.assertTrue(rows[1].startswith('old@x.ca,Ola'))
        self.assertIn("'=cmd", rows[2])  # spreadsheet formulas stay text

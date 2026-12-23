"""Weekly member count email to info@ (Banks, 2026-12-23: "auto get the app to send the number of users").

Totals only, never a name or an email address, and only to MEMBER_COUNT_EMAIL (info@ by default).
Staff and admin accounts are left out. "Active" means the member signed in, uploaded a resume or
typed their skills, or got a career report in the period: a member who stays signed in on their
phone doesn't sign in again, so sign-ins alone would undercount.
"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db.models import Q
from django.utils import timezone

SUBJECT = 'Weekly member count'


def _active_since(members, since):
    return members.filter(Q(last_login__gte=since) | Q(date_joined__gte=since)
                          | Q(skill_profiles__created_at__gte=since)
                          | Q(gap_reports__created_at__gte=since)).distinct().count()


def counts(now=None):
    now = now or timezone.now()
    week, month = now - timedelta(days=7), now - timedelta(days=30)
    members = User.objects.filter(is_staff=False, is_superuser=False, is_active=True)
    return {
        'total': members.count(),
        'confirmed': members.filter(profile__email_confirmed_at__isnull=False).count(),
        'new_7d': members.filter(date_joined__gte=week).count(),
        'new_30d': members.filter(date_joined__gte=month).count(),
        'active_7d': _active_since(members, week),
        'active_30d': _active_since(members, month),
        'signed_in_7d': members.filter(last_login__gte=week).count(),
        # Members who joined over 30 days ago: how many came back this week, how many have gone quiet
        'returning_7d': _active_since(members.filter(date_joined__lt=month), week),
        'dormant_30d': members.count() - _active_since(members, month),
    }


def body(c):
    return '\n'.join([
        'BCN career app, member count',
        '',
        f"Members in total: {c['total']} ({c['confirmed']} confirmed their email)",
        f"New this week: {c['new_7d']}",
        f"New in the last 30 days: {c['new_30d']}",
        f"Active this week: {c['active_7d']} (signed in, added a resume or skills, or got a report)",
        f"Active in the last 30 days: {c['active_30d']}",
        f"Signed in this week: {c['signed_in_7d']}",
        '',
        'Older members (joined over 30 days ago)',
        f"Came back this week: {c['returning_7d']}",
        f"Not active in the last 30 days: {c['dormant_30d']}",
        '',
        'Staff and admin accounts are not counted. Deleted accounts drop out of every number.',
        'More detail (sign-up to report steps, visits): the Page views page in the app admin.',
    ])


def send(now=None):
    c = counts(now)
    send_mail(SUBJECT, body(c), settings.DEFAULT_FROM_EMAIL, [settings.MEMBER_COUNT_EMAIL])
    return c

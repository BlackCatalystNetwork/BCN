"""Sign-up to report counts, by journey stage (SEO sprint, Banks 2026-12-14).

Answers "are people who find the app actually using it, and how many are preparing before they
arrive?" from the app's own tables, as totals only. Nothing leaves the server and no member is
named: each number is a count of accounts. Accounts that were deleted are no longer counted.

Steps, for accounts created since a date:
  signed_up        created an account
  chose_stage      answered "where are you in your journey?"
  started          shared their experience (uploaded a resume or typed their skills)
  completed        got a career report
"""
from datetime import timedelta

from django.db.models import Count, Exists, OuterRef, Q
from django.utils import timezone

from .models import JOURNEY_CHOICES, GapReport, Profile, SkillProfile

STEPS = [('signed_up', 'Signed up'), ('chose_stage', 'Chose a journey stage'),
         ('started', 'Shared their experience'), ('completed', 'Got a career report')]
NO_STAGE = ''


def funnel(days=30):
    """{'since': date, 'rows': [{'stage', 'label', 'signed_up', 'chose_stage', 'started', 'completed'}], 'total': {...}}"""
    since = timezone.localdate() - timedelta(days=days - 1)
    profiles = (Profile.objects.filter(created_at__date__gte=since)
                .annotate(started=Exists(SkillProfile.objects.filter(user=OuterRef('user'))),
                          completed=Exists(GapReport.objects.filter(user=OuterRef('user')))))
    counts = {row['journey_stage']: row for row in profiles.values('journey_stage').annotate(
        signed_up=Count('id'), started_n=Count('id', filter=Q(started=True)),
        completed_n=Count('id', filter=Q(completed=True)))}
    rows = []
    for stage, label in JOURNEY_CHOICES + [(NO_STAGE, 'No stage yet')]:
        c = counts.get(stage, {})
        rows.append({'stage': stage, 'label': label, 'signed_up': c.get('signed_up', 0),
                     'chose_stage': 0 if stage == NO_STAGE else c.get('signed_up', 0),
                     'started': c.get('started_n', 0), 'completed': c.get('completed_n', 0)})
    total = {key: sum(r[key] for r in rows) for key, _ in STEPS}
    return {'since': since, 'rows': rows, 'total': total, 'steps': STEPS}

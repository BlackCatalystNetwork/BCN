from django.conf import settings
from django.core.management.base import BaseCommand

from core import member_count


class Command(BaseCommand):
    help = 'Email the member count (totals only) to MEMBER_COUNT_EMAIL. Empty = off.'

    def handle(self, *args, **opts):
        if not settings.MEMBER_COUNT_EMAIL:
            self.stdout.write('Off: MEMBER_COUNT_EMAIL is empty.')
            return
        c = member_count.send()
        self.stdout.write(f"Sent member count: {c['total']} members, {c['active_7d']} active this week.")

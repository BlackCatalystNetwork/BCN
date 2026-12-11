"""The one-time "share your experience" email after results (core/feedback.py, Banks 2026-10-25)."""
from datetime import timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from . import feedback
from .models import GapReport, Profile, SkillProfile

FORM = 'https://docs.google.com/forms/d/e/test/viewform'
REVIEW = 'https://g.page/r/test/review'


@override_settings(SITE_URL='https://careers.example.ca', STORY_FORM_URL=FORM, GOOGLE_REVIEW_URL=REVIEW)
class ExperienceEmailTests(TestCase):
    def member(self, email, days_ago, confirmed=True):
        u = User.objects.create_user(email, email, 'Longpass123!', first_name='Ada')
        Profile.objects.create(user=u, email_confirmed_at=timezone.now() if confirmed else None)
        sp = SkillProfile.objects.create(user=u, source='manual', extracted_skills=['Excel'])
        r = GapReport.objects.create(user=u, skill_profile=sp, results=[])
        GapReport.objects.filter(pk=r.pk).update(created_at=timezone.now() - timedelta(days=days_ago))
        return u

    def run_command(self):
        call_command('send_experience_emails', stdout=StringIO())

    def test_sent_once_three_days_after_results(self):
        u = self.member('ada@x.ca', days_ago=4)
        self.run_command()
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        for expected in ['Hi Ada', FORM, REVIEW, 'Nothing is shared without your yes',
                         'PMB 92768', 'info@blackcatalystnetwork.ca',
                         'https://careers.example.ca/feedback/stop/']:
            self.assertIn(expected, body)
        self.run_command()  # the daily run never repeats it
        self.assertEqual(len(mail.outbox), 1)
        self.assertIsNotNone(Profile.objects.get(user=u).experience_email_sent_at)

    def test_not_too_soon_not_old_backlog_not_unconfirmed(self):
        self.member('new@x.ca', days_ago=1)
        self.member('old@x.ca', days_ago=90)
        self.member('unconfirmed@x.ca', days_ago=5, confirmed=False)
        self.run_command()
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(STORY_FORM_URL='', GOOGLE_REVIEW_URL='')
    def test_off_until_a_link_is_set(self):
        self.member('ada@x.ca', days_ago=4)
        self.run_command()
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(GOOGLE_REVIEW_URL='')
    def test_only_the_links_that_are_set(self):
        self.member('ada@x.ca', days_ago=4)
        self.run_command()
        self.assertIn(FORM, mail.outbox[0].body)
        self.assertNotIn('Google review', mail.outbox[0].body)

    def test_stop_link_asks_then_turns_it_off(self):
        u = self.member('ada@x.ca', days_ago=4)
        link = feedback.feedback_off_link(u).replace('https://careers.example.ca', '')
        self.assertContains(self.client.get(link), 'Stop these emails')
        self.assertFalse(Profile.objects.get(user=u).feedback_emails_off)  # opening it changes nothing
        self.client.post(link)
        self.assertTrue(Profile.objects.get(user=u).feedback_emails_off)
        self.run_command()
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(self.client.get('/feedback/stop/bad-token/').status_code, 404)

    def test_footer_links(self):
        html = self.client.get('/').content.decode()
        self.assertIn(f'href="{FORM}"', html)
        self.assertIn(f'href="{REVIEW}"', html)
        self.assertIn('href="https://buy.stripe.com/cNifZhaFIbgA6Oea7VfIs0d" class="py-2.5 text-white hover:underline">Support BCN<', html)
        with self.settings(STORY_FORM_URL='', GOOGLE_REVIEW_URL='', SUPPORT_URL=''):
            html = self.client.get('/').content.decode()
        self.assertNotIn('Share your story', html)
        self.assertNotIn('Review us on Google', html)
        self.assertNotIn('Support BCN', html)

    def test_feedback_button_offers_whatsapp_and_email(self):
        # Banks, 2026-12-09: floating Feedback button opens a chooser, not one link
        html = self.client.get('/').content.decode()
        self.assertIn('href="https://wa.me/14038894257?text=Hi%20Black%20Catalyst%20Network%2C%20I%20have%20feedback%20about%20the%20career%20app%3A%20"', html)
        self.assertIn('href="mailto:info@blackcatalystnetwork.ca?subject=Feedback%20on%20the%20BCN%20career%20app&amp;body=Hi%20Black%20Catalyst%20Network%2C%20I%20have%20feedback%20about%20the%20career%20app%3A%20"', html)
        self.assertIn('aria-label="Give feedback"', html)
        self.assertIn('aria-expanded="false"', html)
        self.assertIn('WhatsApp<span class="sr-only"> (opens in new tab)</span>', html)
        self.assertIn('>Email</a>', html)

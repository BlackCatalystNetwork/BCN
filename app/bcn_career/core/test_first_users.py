"""Fixes from the five first-user QA runs (impatient, skeptic, mobile, non-native English, breaker), 2026-10-28."""
import tempfile

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from .models import GapReport, Profile, SkillProfile
from .test_phase2_data import docx_bytes

PASSWORD = 'Longpass123!'


def member(email='a@x.ca', confirmed=True, **profile):
    u = User.objects.create_user(email, email, PASSWORD, first_name='Ada')
    Profile.objects.create(user=u, city='Calgary', country='Canada',
                           email_confirmed_at=timezone.now() if confirmed else None, **profile)
    return u


def gap_report(user):
    sp = SkillProfile.objects.create(user=user, source='manual_entry', extracted_skills=['Excel'])
    return GapReport.objects.create(user=user, skill_profile=sp, results=[])


class NextStepTests(TestCase):
    """Confirming an email or signing in used to jump to /resume/, skipping the journey and sector steps."""

    def setUp(self):
        cache.clear()

    def login(self, **extra):
        return self.client.post('/login/', {'email': 'a@x.ca', 'password': PASSWORD, **extra})

    def test_new_member_starts_at_journey_then_sector(self):
        member()
        self.assertRedirects(self.login(), '/journey/', fetch_redirect_response=False)
        Profile.objects.update(journey_stage='been_here')
        self.assertRedirects(self.login(), '/sector/', fetch_redirect_response=False)
        Profile.objects.update(target_sectors=['finance'])
        self.assertRedirects(self.login(), '/resume/', fetch_redirect_response=False)

    def test_returning_member_lands_on_results(self):
        gap_report(member(journey_stage='been_here', target_sectors=['finance']))
        self.assertRedirects(self.login(), '/results/', fetch_redirect_response=False)

    def test_login_honours_safe_next_only(self):
        member()
        self.assertRedirects(self.login(next='/profile/'), '/profile/', fetch_redirect_response=False)
        self.assertRedirects(self.login(next='https://evil.example/'), '/journey/', fetch_redirect_response=False)

    def test_login_page_keeps_next_and_email(self):
        member()
        self.assertContains(self.client.get('/login/?next=/results/'), 'name="next" value="/results/"')
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': 'wrong'})
        self.assertContains(r, 'value="a@x.ca"')

    @override_settings(EMAIL_CONFIRMATION_REQUIRED=True)
    def test_confirmed_page_continues_to_journey(self):
        from .email_confirm import make_token
        u = member(confirmed=False)
        self.client.force_login(u)
        r = self.client.get(f'/confirm-email/{make_token(u)}/')
        self.assertContains(r, 'href="/journey/"')

    @override_settings(EMAIL_CONFIRMATION_REQUIRED=True)
    def test_someone_elses_link_says_so(self):
        from .email_confirm import make_token
        other = member('b@x.ca', confirmed=False)
        self.client.force_login(member())
        r = self.client.get(f'/confirm-email/{make_token(other)}/')
        self.assertContains(r, 'different account')

    def test_resend_link_typed_in_redirects_instead_of_blank_page(self):
        self.client.force_login(member(confirmed=False))
        self.assertRedirects(self.client.get('/confirm-email/resend/'), '/confirm-email/',
                             fetch_redirect_response=False)

    @override_settings(EMAIL_CONFIRMATION_REQUIRED=True)
    def test_header_hides_member_links_until_confirmed(self):
        self.client.force_login(member(confirmed=False))
        html = self.client.get('/confirm-email/').content.decode()
        self.assertNotIn('>My results<', html)
        self.assertNotIn('>Community<', html)


class StepScreenTests(TestCase):
    def setUp(self):
        self.client.force_login(member(journey_stage='just_arrived', target_sectors=['finance']))

    def test_journey_without_choice_says_so(self):
        self.assertContains(self.client.post('/journey/', {}), 'Choose one to continue.')

    def test_saved_answers_are_preselected(self):
        self.assertContains(self.client.get('/journey/'), 'value="just_arrived" checked')
        self.assertContains(self.client.get('/sector/'), 'value="finance"\n            checked')


class SignupFormTests(TestCase):
    def setUp(self):
        cache.clear()

    def post(self, **changes):
        data = {'name': 'Ada Obi', 'email': 'ada@example.com', 'city': 'Calgary', 'country': 'Canada',
                'password': PASSWORD, 'consent': 'on', 'age_confirm': 'on'}
        data.update(changes)
        return self.client.post('/signup/', {k: v for k, v in data.items() if v is not None})

    def test_error_keeps_ticks_but_never_echoes_password(self):
        r = self.post(city='')
        self.assertContains(r, 'Type your city.')
        html = r.content.decode()
        self.assertNotIn(PASSWORD, html)
        self.assertContains(r, 'Type your password again.')
        self.assertRegex(html, r'name="consent" value="1" required checked')

    def test_bad_password_is_cleared_and_says_what_is_missing(self):
        r = self.post(password='chidi12345')
        self.assertContains(r, 'Add a symbol (like ! @ # $) to your password. Type your password again.')
        self.assertNotIn('value="chidi12345"', r.content.decode())

    def test_email_and_length_checks(self):
        self.assertContains(self.post(email='a@b'), 'Type a full email address')
        self.assertContains(self.post(name='x' * 101), 'Use 100 characters or fewer.')
        self.assertFalse(User.objects.exists())

    def test_inputs_help_phones_autofill(self):
        html = self.client.get('/signup/').content.decode()
        for value in ['name', 'email', 'address-level2', 'country-name', 'new-password']:
            self.assertIn(f'autocomplete="{value}"', html)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ResumeAndSkillsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.u = member(journey_stage='been_here', target_sectors=['finance'])
        self.client.force_login(self.u)

    def test_unreadable_file_does_not_use_an_upload(self):
        empty = docx_bytes([])
        r = self.client.post('/resume/', {'mode': 'upload', 'resume': SimpleUploadedFile(
            'cv.docx', empty, content_type='application/octet-stream')})
        self.assertContains(r, 'use up one of your uploads')
        self.assertContains(r, 'name="add_skills"')
        self.assertFalse(SkillProfile.objects.filter(source='resume_upload').exists())

    def test_upload_error_keeps_typed_answers(self):
        r = self.client.post('/resume/', {'mode': 'upload', 'current_title': 'Accountant', 'resume': SimpleUploadedFile(
            'cv.pdf', b'just text', content_type='application/pdf')})
        self.assertContains(r, 'value="Accountant"')

    def test_skills_can_be_added_on_the_review_screen(self):
        self.client.post('/resume/', {'mode': 'manual', 'top_skills': 'Excel'})
        self.client.post('/skills/', {'skills': ['Excel'], 'add_skills': 'Bookkeeping, Excel, ' + 'x' * 300})
        sp = SkillProfile.objects.get(user=self.u)
        self.assertEqual(sp.extracted_skills, ['Excel', 'Bookkeeping', 'x' * 100])

    def test_nothing_kept_or_added_asks_again(self):
        self.client.post('/resume/', {'mode': 'manual', 'top_skills': 'Excel'})
        self.assertContains(self.client.post('/skills/', {}), 'Keep or add at least one skill')

    def test_accounts_payable_and_sage_are_read(self):
        from .resume_parser import skills_from_text
        found = skills_from_text('Managed accounts payable and accounts receivable. Used QuickBooks and Sage.')
        self.assertIn('Accounts payable and receivable', found)
        self.assertIn('Sage 50', found)


class RoundTwoTests(TestCase):
    """What the second run of the five users found (2026-10-28)."""

    def setUp(self):
        self.u = member(journey_stage='been_here', target_sectors=['finance'])
        self.client.force_login(self.u)

    def test_form_only_pages_redirect_when_opened_by_address(self):
        for url, to in (('/results/email/', '/results/'), ('/results/add-skills/', '/results/'),
                        ('/profile/delete/', '/profile/')):
            self.assertRedirects(self.client.get(url), to, fetch_redirect_response=False)

    def test_profile_caps_name_length(self):
        r = self.client.post('/profile/', {'section': 'account', 'first_name': 'x' * 101, 'city': 'Calgary',
                                           'country': 'Canada'})
        self.assertContains(r, 'Use 100 characters or fewer.')
        self.assertEqual(User.objects.get(pk=self.u.pk).first_name, 'Ada')

    def test_no_matches_without_sectors_links_to_sectors(self):
        Profile.objects.filter(user=self.u).update(target_sectors=[])
        gap_report(self.u)
        self.assertContains(self.client.get('/results/'), 'Choose the sectors you want')

    def test_profile_shows_journey_in_the_screens_words(self):
        self.assertContains(self.client.get('/profile/'), 'In Canada 6 months or more')

    def test_talent_update_keeps_saved_work_answer(self):
        from talent.forms import TalentOptInForm
        from talent.models import TalentProfile
        html = str(TalentOptInForm(instance=TalentProfile(work_authorized=True))['work_authorized'])
        self.assertIn('<option value="true" selected>', html)

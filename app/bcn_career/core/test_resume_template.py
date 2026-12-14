from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .models import Profile, SkillProfile
from .views import RESUME_DOWNLOADS


class ResumeTemplatePageTests(TestCase):
    """Free ATS resume template (Banks, 2026-10-23): public, no account, linked from the key places."""

    def test_page_is_public_and_lists_every_download(self):
        r = self.client.get('/careers/resume-template/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('ATS resume template', html)
        self.assertIn('Never put your SIN', html)
        for d in RESUME_DOWNLOADS:
            self.assertIn(f"/careers/resume-template/download/{d['slug']}/", html)
            self.assertTrue((Path(settings.BASE_DIR) / 'static' / d['file']).is_file(), d['file'])
        self.assertNotIn('PureParse', html)

    def test_linked_from_header_and_footer_not_homepage_body(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))
        # Footer on every page; a tab on the Explore careers pages (Banks: one header link, short homepage)
        home = self.client.get('/').content.decode()
        self.assertEqual(home.count('/careers/resume-template/'), 1)
        self.assertNotIn('Your resume might be the problem', home)
        self.assertEqual(self.client.get('/careers/emerging/').content.decode().count('/careers/resume-template/'), 3)

    def test_in_sitemap(self):
        self.assertContains(self.client.get('/sitemap.xml'), '/careers/resume-template/')

    def test_low_read_banner_only_for_thin_resume_reads(self):
        user = User.objects.create_user('ada', 'ada@x.ca', 'Plantain-Harbour-7')
        Profile.objects.create(user=user)
        self.client.force_login(user)
        for skills, shown in [(['Excel', 'Payroll'], True), ([f'Skill {i}' for i in range(12)], False)]:
            sp = SkillProfile.objects.create(user=user, source='resume_upload', extracted_skills=skills)
            session = self.client.session
            session['skill_profile_id'] = str(sp.id)
            session.save()
            html = self.client.get('/skills/').content.decode()
            self.assertEqual('We could only read part of your resume' in html, shown, skills)
        sp = SkillProfile.objects.create(user=user, source='manual_entry', extracted_skills=['Excel'])
        session = self.client.session
        session['skill_profile_id'] = str(sp.id)
        session.save()
        self.assertNotIn('We could only read part', self.client.get('/skills/').content.decode())

"""Internal linking and the hub checklist (SEO remediation, Banks 2026-12-14): tools link to each
other using the occupation identifiers already in the data, and the before-you-arrive page carries an
optional checklist visitors can tick and copy without an account. Progress stays on their device."""
import re

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .before_you_arrive import CHECKLIST
from .normalize import TITLE_EQUIVALENTS
from .skills_by_role import role_slug, title_equivalents_for
from .titles import entries
from .work_while_you_qualify import has_page, licensed_ids

HUB = '/careers/before-you-arrive/'


class ChecklistTests(TestCase):
    def test_checklist_is_on_the_page_with_account_labels_and_plain_text(self):
        html = self.client.get(HUB).content.decode()
        self.assertIn('Your preparation checklist', html)
        self.assertIn('data-checklist', html)
        self.assertIn('js/checklist.js', html)
        tasks = [t for _, group in CHECKLIST for t in group]
        self.assertEqual(html.count('data-checklist-item'), len(tasks))
        for label, name, needs_account in tasks:
            self.assertIn(label, html)
            self.assertIn(f'href="{reverse(name)}"', html, name)
        self.assertIn('No account needed', html)
        self.assertIn('Free account', html)
        # Plain-text copy works without JavaScript, and nothing is posted anywhere
        self.assertIn('Checklist as plain text', html)
        self.assertIn('[ ] Find what your job is called in Canada', html)
        self.assertNotIn('checklist', re.findall(r'<form[^>]*action="([^"]*)"', html)[0] if '<form' in html else '')

    def test_checklist_links_all_work(self):
        for _, group in CHECKLIST:
            for _, name, _ in group:
                self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)


class LinkingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_skills_page_links_the_titles_that_map_to_it(self):
        # A role some international titles map to, found from the data itself
        job_id = next(e[2][0] for e in TITLE_EQUIVALENTS if e[2] and title_equivalents_for(e[2][0]))
        html = self.client.get(f'/careers/skills/{role_slug(job_id)}/').content.decode()
        self.assertIn('Called something else where you worked?', html)
        for entry in title_equivalents_for(job_id):
            self.assertIn(f'href="/careers/job-titles/{entry["slug"]}/"', html, entry['slug'])

    def test_job_title_page_links_the_licence_page_and_the_hub(self):
        # A title whose matched roles include a licensed profession
        entry = next(e for e in entries()
                     if any(has_page(j) for j in TITLE_EQUIVALENTS[e['index']][2]))
        html = self.client.get(f"/careers/job-titles/{entry['slug']}/").content.decode()
        self.assertIn('Work you can start while you qualify', html)
        self.assertIn(f'href="{HUB}"', html)

    def test_emerging_and_directory_link_into_the_tools(self):
        emerging = self.client.get('/careers/emerging/').content.decode()
        self.assertRegex(emerging, r'href="/careers/skills/[a-z0-9-]+/"')
        directory = self.client.get('/careers/hiring-across-canada/').content.decode()
        for path in (HUB, '/careers/job-titles/', '/careers/skills/', '/careers/resume-check/'):
            self.assertIn(f'href="{path}"', directory, path)

    def test_qualify_page_links_hub_titles_and_employers(self):
        slug = role_slug(licensed_ids()[0])
        html = self.client.get(f'/careers/work-while-you-qualify/{slug}/').content.decode()
        for path in (HUB, '/careers/job-titles/', '/careers/hiring-across-canada/'):
            self.assertIn(f'href="{path}"', html, path)

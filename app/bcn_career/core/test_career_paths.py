import re

from django.core.management import call_command
from django.template import Context, Template
from django.test import SimpleTestCase, TestCase, override_settings

from .career_paths import CAREER_PATHS, CERT_VALUES, FIELDS, missing_roles, paths_for_role, stories_for_role
from .models import JobTitle

MONEY = re.compile(r'\$|\bsalar|\bwages?\b|\bper hour\b|\b\d+k\b', re.I)


def all_text(value):
    if isinstance(value, dict):
        return ' '.join(all_text(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return ' '.join(all_text(v) for v in value)
    return '' if value is None else str(value)


class CareerPathShapeTests(SimpleTestCase):
    def test_every_entry_has_every_field_and_nothing_else(self):
        for p in CAREER_PATHS:
            self.assertEqual(set(p), set(FIELDS), p['id'])

    def test_ids_are_unique(self):
        ids = [p['id'] for p in CAREER_PATHS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_certificate_values(self):
        for p in CAREER_PATHS:
            for c in p['certificates']:
                self.assertEqual(set(c), {'name', 'value', 'said'}, p['id'])
                self.assertIn(c['value'], CERT_VALUES, p['id'])

    def test_licence_shape(self):
        for p in CAREER_PATHS:
            if p['licence'] is not None:
                self.assertEqual(set(p['licence']), {'needed', 'regulator', 'protected_title', 'steps'}, p['id'])

    def test_source_is_an_anonymous_interview_with_a_guide(self):
        for p in CAREER_PATHS:
            s = p['source']
            self.assertEqual(s['kind'], 'interview', p['id'])
            self.assertRegex(s['guide'], r'^/resources/[a-z0-9-]+/$', p['id'])
            self.assertRegex(s['published'], r'^\d{4}-\d{2}-\d{2}$', p['id'])
            self.assertTrue(s['interviewee'].startswith('Anonymous'), p['id'])

    def test_checked_facts_name_a_source_and_a_date(self):
        for p in CAREER_PATHS:
            for c in p['checked']:
                self.assertEqual(set(c), {'fact', 'source', 'date', 'result'}, p['id'])
                self.assertTrue(c['source'].startswith('https://'), p['id'])
                self.assertRegex(c['date'], r'^\d{4}-\d{2}-\d{2}$', p['id'])

    def test_no_pay_or_cost_figures(self):
        for p in CAREER_PATHS:
            self.assertIsNone(MONEY.search(all_text(p)), p['id'])

    def test_role_on_a_path_is_either_in_the_app_or_listed_as_missing(self):
        for p in CAREER_PATHS:
            self.assertTrue(p['app_role_ids'] or p['missing_from_app'], p['id'])


@override_settings(WEBSITE_URL='https://blackcatalystnetwork.ca')
class CareerPathAppRoleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_app_role_ids_are_real_roles(self):
        for p in CAREER_PATHS:
            for role in p['app_role_ids']:
                self.assertTrue(JobTitle.objects.filter(id=role).exists(), f"{p['id']}: {role}")

    def test_lookups(self):
        self.assertIn('business_analyst_to_grc', [p['id'] for p in paths_for_role('it_risk_grc_analyst')])

    def test_roles_members_moved_into_are_in_the_app(self):
        # Added 2026-12-12 (core/jobs_member_paths.py); only engineering stays out on purpose.
        for role in ['pricing_analyst', 'technical_program_manager', 'food_product_developer',
                     'market_liquidity_risk_analyst']:
            self.assertTrue(JobTitle.objects.filter(id=role).exists(), role)
            self.assertTrue(paths_for_role(role), role)
        self.assertEqual([p for _, p in missing_roles()], ['electrical_engineer_to_peng'])

    def test_every_story_has_a_short_title(self):
        for p in CAREER_PATHS:
            self.assertTrue(0 < len(p['source']['title']) <= 60, p['id'])
            self.assertNotIn('→', p['source']['title'])

    def test_match_card_links_the_member_story(self):
        stories = stories_for_role('pricing_analyst')
        self.assertEqual(stories[0], {'title': 'Soil technician to pricing analyst',
                                      'url': 'https://blackcatalystnetwork.ca/resources/'
                                             'soil-technician-to-pricing-analyst-in-canada/'})
        self.assertLessEqual(len(stories_for_role('project_manager')), 2)
        self.assertEqual(stories_for_role('aml_analyst'), [])
        html = Template('{% load bcn %}{% include "components/match_card.html" %}').render(Context({
            'r': {'job_id': 'pricing_analyst', 'title': 'Pricing Analyst', 'score': 80}}))
        self.assertIn('Member stories', html)
        self.assertIn('href="https://blackcatalystnetwork.ca/resources/soil-technician-to-pricing-analyst-in-canada/"',
                      html)

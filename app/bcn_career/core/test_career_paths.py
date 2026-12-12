import re

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from .career_paths import CAREER_PATHS, CERT_VALUES, FIELDS, missing_roles, paths_for_role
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
        self.assertIn('Pricing analyst', [r for r, _ in missing_roles()])

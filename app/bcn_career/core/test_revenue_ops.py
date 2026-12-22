"""Revenue Operations / GTM Analyst path for data analysts (Banks, 2026-12-22)."""
from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import normalize_title
from .role_summaries import ROLE_INFO
from .us_titles import US_TITLES

ROLE = 'revenue_operations_analyst'
DATA_ANALYST_SKILLS = ['SQL', 'Power BI', 'Excel', 'Python', 'Data storytelling']


class RevenueOpsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_role_is_seeded_with_summary_and_us_titles(self):
        job = JobTitle.objects.get(id=ROLE)
        self.assertEqual(job.title, 'Revenue Operations / GTM Analyst')
        self.assertIn(ROLE, ROLE_INFO)
        self.assertIn(ROLE, US_TITLES)

    def test_gtm_and_revops_titles_map_to_the_role(self):
        for title in ['GTM Analyst', 'Go-to-market analyst', 'RevOps Analyst', 'Sales Operations Analyst']:
            eq = normalize_title(title)
            self.assertIsNotNone(eq, title)
            self.assertEqual(eq['job_ids'][0], ROLE)
            self.assertIn('GTM Analyst', eq['note'])

    def test_a_data_analyst_sees_the_path(self):
        results = get_results_for_user(DATA_ANALYST_SKILLS, ['technology'], current_title='Data Analyst')
        self.assertIn(ROLE, [r['job'].id for r in results])

    def test_revenue_wording_counts(self):
        job = JobTitle.objects.get(id=ROLE)
        r = score_match(DATA_ANALYST_SKILLS + ['Salesforce', 'conversion rates', 'revenue forecasting', 'CAC'], job)
        self.assertIn('CRM (Salesforce or HubSpot)', r['core_matched'])
        self.assertIn('Funnel and conversion analysis', r['core_matched'])
        self.assertIn('Sales forecasting', r['core_matched'])
        self.assertIn('Customer acquisition cost (CAC)', r['supporting_matched'])

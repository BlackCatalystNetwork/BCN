from django.core.management import call_command
from django.test import TestCase

from .jobs_gtm_revenue import GTM_REVENUE_JOBS
from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import normalize_title
from .resume_parser import skills_from_text
from .role_summaries import ROLE_INFO
from .us_titles import US_TITLES

# A data analyst who moved closer to revenue (Banks, 2026-12-22): dashboards and funnels,
# CAC and conversion by channel, launch plans across product, sales and marketing.
GTM_RESUME = """
Data Analyst, Revenue Operations. Built dashboards and multiple sales funnels in SQL and Power BI;
measured channels with CAC and conversion metrics in Salesforce and HubSpot; supported go-to-market
launch planning with product, sales and marketing; tracked pipeline reporting for revenue teams.
Excel and Google Analytics. Presented findings to sales and marketing leaders.
"""


class GtmRevenueLaneTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_lane_is_seeded_complete(self):
        for job in GTM_REVENUE_JOBS:
            self.assertTrue(JobTitle.objects.filter(id=job['id']).exists(), job['id'])
            self.assertIn(job['id'], ROLE_INFO, job['id'])
            self.assertIn(job['id'], US_TITLES, job['id'])
            self.assertEqual(len(job['core_skills']), 5, job['id'])
            self.assertTrue(job['supporting_skills'] and job['recommended_actions']
                            and job['terminology_gap'], job['id'])
            text = (job['terminology_gap'] + ' '.join(job['recommended_actions'])).lower()
            self.assertNotIn('in demand', text, job['id'])
            self.assertNotIn('$', text, job['id'])

    def test_titles_map_to_the_lane(self):
        for title in ('GTM Analyst', 'Go To Market Analyst', 'Revenue Operations Analyst',
                      'RevOps Analyst', 'Senior Sales Operations Analyst',
                      'Marketing Operations Analyst', 'Growth Analyst'):
            self.assertEqual(normalize_title(title)['job_ids'][0], 'gtm_revenue_analyst', title)

    def test_data_analyst_skills_surface_the_lane(self):
        skills = ['SQL', 'Power BI', 'Dashboards', 'Funnel analysis', 'Salesforce',
                  'Excel', 'Data storytelling']
        ids = [r['job'].id for r in get_results_for_user(skills, ['technology'])]
        self.assertIn('gtm_revenue_analyst', ids)

    def test_gtm_resume_scores_strong(self):
        skills = skills_from_text(GTM_RESUME)
        result = score_match(skills, JobTitle.objects.get(id='gtm_revenue_analyst'))
        self.assertGreaterEqual(result['score'], 80)
        for skill in ('SQL', 'Revenue funnel analysis (CAC and conversion)',
                      'CRM reporting (Salesforce or HubSpot)', 'Dashboards (Power BI or Tableau)',
                      'Go-to-market launch planning'):
            self.assertIn(skill, result['core_matched'], skill)

    def test_preferred_certs_do_not_hard_cap(self):
        # HubSpot / Trailhead are preferred, not a licence: cap is 85, never 70.
        job = JobTitle.objects.get(id='gtm_revenue_analyst')
        skills = list(job.core_skills) + list(job.supporting_skills)
        self.assertEqual(score_match(skills, job)['score'], 85)

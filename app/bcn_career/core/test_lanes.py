from django.core.management import call_command
from django.test import TestCase

from .jobs_lanes import LANE_JOBS
from .matching import get_results_for_user, score_match
from .models import SECTOR_CHOICES, SECTOR_STATUS, JobTitle
from .normalize import normalize_skills, normalize_title

NEW_SECTORS = ['health_community', 'transport_manufacturing', 'retail_hospitality', 'science_agriculture',
               'creative_language']
TRADES = {'electrician', 'plumber', 'welder', 'carpenter', 'hvac_technician', 'automotive_service_technician',
          'industrial_mechanic', 'heavy_equipment_operator', 'construction_supervisor', 'hairstylist'}


class LaneTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_new_sectors_are_selectable(self):
        keys = dict(SECTOR_CHOICES)
        for s in NEW_SECTORS:
            self.assertIn(s, keys)
            self.assertEqual(SECTOR_STATUS[s], 'complete')
            self.assertTrue(JobTitle.objects.filter(sector=s).exists(), s)

    def test_50_roles_seeded_and_trades_stay_out(self):
        ids = {j['id'] for j in LANE_JOBS}
        self.assertEqual(len(ids), 50)
        self.assertEqual(JobTitle.objects.filter(id__in=ids).count(), 50)
        self.assertFalse(ids & TRADES)
        self.assertFalse(JobTitle.objects.filter(id__in=TRADES).exists())

    def test_every_lane_role_is_complete(self):
        for j in LANE_JOBS:
            self.assertEqual(len(j['core_skills']), 5, j['id'])
            self.assertTrue(j['supporting_skills'] and j['recommended_actions'] and j['terminology_gap'], j['id'])

    def test_no_demand_claims(self):
        for j in LANE_JOBS:
            text = (j['terminology_gap'] + ' '.join(j['recommended_actions'])).lower()
            self.assertNotIn('in demand', text, j['id'])
            self.assertNotIn('$', text, j['id'])

    def test_caregiver_matches_health_care_aide(self):
        skills = normalize_skills(['Caregiving', 'First aid and CPR', 'Meal preparation', 'Observation and reporting',
                                   'Safe patient handling'])
        ids = [r['job'].id for r in get_results_for_user(skills, ['health_community'])]
        self.assertIn('personal_support_worker', ids)

    def test_licensed_roles_capped_without_licence(self):
        skills = normalize_skills(['Patient assessment', 'Care planning', 'Medication administration',
                                   'Clinical documentation', 'Infection prevention and control', 'Teamwork',
                                   'Patient education', 'Electronic health records'])
        self.assertEqual(score_match(skills, JobTitle.objects.get(id='registered_nurse'))['score'], 70)

    def test_new_title_translations(self):
        self.assertEqual(normalize_title('Staff Nurse')['job_ids'][0], 'registered_nurse')
        self.assertEqual(normalize_title('Town Planner')['job_ids'][0], 'urban_planner')
        self.assertEqual(normalize_title('Medical Laboratory Scientist')['job_ids'][0],
                         'medical_laboratory_technologist')
        self.assertEqual(normalize_title('Information Security Officer')['job_ids'][0], 'cybersecurity_analyst')

    def test_regulatory_skills_match_the_new_lane(self):
        # Banks, 2026-12-09: a manufacturing / regulatory resume had no lane to match,
        # so its skills matched nothing outside IT and finance
        skills = ['Regulatory compliance', 'HACCP', 'Food safety', 'Quality audits', 'Record keeping']
        ids = [r['job'].id for r in get_results_for_user(skills, ['science_agriculture'])]
        self.assertIn('regulatory_affairs_associate', ids)

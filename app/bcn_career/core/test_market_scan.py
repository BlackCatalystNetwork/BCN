import re

from django.core.management import call_command
from django.test import TestCase

from .market_scan import MARKET_SCAN
from .models import JobTitle
from .normalize import normalize_title, skills_in_text


class MarketScanTests(TestCase):
    """Market scan of 251 postings (2026-10-22) applied to 49 of the 50 lane roles."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_every_scanned_role_exists_and_is_updated(self):
        for job_id, scan in MARKET_SCAN.items():
            job = JobTitle.objects.get(id=job_id)
            if 'supporting' in scan:
                self.assertEqual(job.supporting_skills, scan['supporting'], job_id)
            if scan.get('note'):
                self.assertIn(scan['note'], job.terminology_gap, job_id)

    def test_supporting_lists_stay_short(self):
        for job_id, scan in MARKET_SCAN.items():
            self.assertLessEqual(len(scan.get('supporting', [])), 5, job_id)

    def test_no_figures_in_notes(self):
        for job_id, scan in MARKET_SCAN.items():
            self.assertIsNone(re.search(r'\d+ of \d+|\d+ ?%', scan.get('note', '')), job_id)

    def test_dispatcher_needs_no_licence(self):
        self.assertEqual(JobTitle.objects.get(id='dispatcher').missing_certifications, [])

    def test_named_software_is_recognised(self):
        self.assertIn('Hotel software (Opera)', skills_in_text('Used Opera PMS at the front desk'))
        self.assertIn('Property management software (Yardi)', skills_in_text('Managed rent roll in Yardi'))
        self.assertIn('Sage 50', skills_in_text('Bookkeeping in Sage 50'))

    def test_scan_titles_map(self):
        self.assertEqual(normalize_title('AZ Driver')['job_ids'][0], 'truck_driver')
        self.assertEqual(normalize_title('Guest Service Agent')['job_ids'][0], 'hotel_front_desk_agent')
        self.assertEqual(normalize_title('Unit Clerk')['job_ids'][0], 'medical_office_assistant')

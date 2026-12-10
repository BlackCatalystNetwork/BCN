from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import (SKILL_EQUIVALENTS, TITLE_EQUIVALENTS, normalize_skills,
                        normalize_title, skills_in_text)

RO_SKILLS = ['Deposit mobilisation', 'Cross-selling', 'Customer service', 'Account opening']


class NormalizeTitleTests(SimpleTestCase):
    def test_relationship_officer_maps_to_account_manager(self):
        eq = normalize_title('Relationship Officer')
        self.assertIn('account_manager', eq['job_ids'])
        self.assertIn('client_relations', eq['job_ids'])
        self.assertEqual(eq['note'], '"Relationship Officer" is usually called '
                                     'Account Manager, Client Relations Manager or Personal Banking Advisor in Canada.')

    def test_grades_punctuation_and_abbreviations(self):
        for title in ['Senior Relationship Officer', 'relationship officer II',
                      'Snr. RO, Corporate Banking', 'RM (SME)']:
            self.assertIn('account_manager', normalize_title(title)['job_ids'], title)

    def test_longest_pattern_wins(self):
        # "Internal Control Officer" is compliance, not the generic "officer" of another row
        self.assertEqual(normalize_title('Internal Control Officer')['job_ids'],
                         ['compliance_officer', 'aml_analyst'])
        self.assertEqual(normalize_title('HSE Officer')['job_ids'], ['safety_coordinator'])
        self.assertEqual(normalize_title('Accounts Officer')['job_ids'][0], 'financial_analyst')

    def test_whole_words_only(self):
        # "pa" inside "Paralegal" must not read as "personal assistant"
        self.assertIsNone(normalize_title('Paralegal'))
        self.assertIsNone(normalize_title('Pastor'))

    def test_unknown_or_empty(self):
        self.assertIsNone(normalize_title('Astronaut'))
        self.assertIsNone(normalize_title(''))
        self.assertIsNone(normalize_title(None))

    def test_custom_note_for_licensed_roles(self):
        note = normalize_title('Legal Practitioner')['note']
        self.assertIn('NCA assessment', note)
        self.assertNotIn('usually called', note)

    def test_bare_generic_words_do_not_match_duty_text(self):
        # Banks, 2026-12-09: a tester's duty bullets about Health Canada NHP and food
        # protein-claim compliance were read as the finance title "Compliance Officer"
        for text in ('Canada protein claim compliance.',
                     'customer technical requirements and Health Canada NHP compliance',
                     'Managed compliance with Health Canada rules'):
            self.assertIsNone(normalize_title(text), text)

    def test_short_compliance_titles_still_map(self):
        eq = normalize_title('Compliance Officer')
        self.assertEqual(eq['job_ids'], ['compliance_officer', 'aml_analyst'])
        self.assertEqual(normalize_title('Head of Compliance')['job_ids'],
                         ['compliance_officer', 'aml_analyst'])

    def test_regulatory_affairs_maps_to_the_new_lane(self):
        eq = normalize_title('Regulatory Affairs Officer')
        self.assertEqual(eq['job_ids'][0], 'regulatory_affairs_associate')
        self.assertEqual(normalize_title('Regulatory Affairs Associate')['note'],
                         '"Regulatory Affairs Associate" is the same title in Canada.')

    def test_quality_assurance_officer_maps_to_manufacturing(self):
        self.assertEqual(normalize_title('Quality Assurance Officer')['job_ids'][0],
                         'manufacturing_quality_inspector')
        self.assertEqual(normalize_title('QA Officer')['job_ids'][0],
                         'manufacturing_quality_inspector')

    def test_same_title_lanes_are_found(self):
        self.assertEqual(normalize_title('Operations Analyst')['job_ids'], ['operations_analyst'])
        self.assertEqual(normalize_title('Research Assistant')['job_ids'], ['research_assistant'])


class NormalizeSkillsTests(SimpleTestCase):
    def test_adds_canonical_skills_and_keeps_originals(self):
        out = normalize_skills(['Deposit mobilisation', 'MS Excel', 'CBN regulations'])
        self.assertEqual(out[:3], ['Deposit mobilisation', 'MS Excel', 'CBN regulations'])
        for skill in ['Account management', 'Relationship building', 'Excel', 'Regulatory compliance']:
            self.assertIn(skill, out)

    def test_no_duplicates(self):
        out = normalize_skills(['Excel', 'MS Excel', 'Microsoft Excel'])
        self.assertEqual(out.count('Excel'), 1)

    def test_skills_in_text(self):
        text = 'Led deposit mobilization and handled STR filing to the NFIU.'
        self.assertEqual(set(skills_in_text(text)),
                         {'Account management', 'Relationship building', 'Client relationship management',
                          'Transaction monitoring'})


class TablesMatchKnowledgeBaseTests(TestCase):
    """Every equivalent must point at a real seeded job and a real KB skill."""

    def setUp(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_job_ids_exist(self):
        ids = set(JobTitle.objects.values_list('id', flat=True))
        for entry in TITLE_EQUIVALENTS:
            for job_id in entry[2]:
                self.assertIn(job_id, ids, entry[0][0])

    def test_canonical_skills_exist(self):
        kb = set()
        for job in JobTitle.objects.all():
            kb.update(job.core_skills + job.supporting_skills)
        for phrase, canonical in SKILL_EQUIVALENTS.items():
            for skill in canonical:
                self.assertIn(skill, kb, phrase)


class MatchingUsesNormalizationTests(TestCase):
    def setUp(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_foreign_skills_score_against_canadian_job(self):
        job = JobTitle.objects.get(id='client_relations')
        result = score_match(RO_SKILLS, job)
        self.assertIn('Account management', result['core_matched'])
        self.assertIn('Issue resolution', result['core_matched'])
        self.assertGreaterEqual(result['score'], 50)

    def test_relationship_officer_sees_canadian_equivalents(self):
        before = {r['job'].id: r for r in get_results_for_user(RO_SKILLS, ['finance'])}
        after = {r['job'].id: r for r in get_results_for_user(
            RO_SKILLS, ['finance'], current_title='Senior Relationship Officer')}

        # Account Manager is in another sector and under 50% on skills alone,
        # so it shows only through the title equivalence, with a boost
        self.assertNotIn('account_manager', before)
        am = after['account_manager']
        self.assertTrue(am['title_equivalent'])
        self.assertGreater(am['score'], score_match(RO_SKILLS, am['job'])['score'])
        self.assertIn('Senior Relationship Officer', am['terminology_note'])

    def test_boost_respects_cert_cap(self):
        results = get_results_for_user(
            ['Regulatory compliance', 'Risk assessment', 'Policy development', 'Audit support',
             'Documentation', 'Excel', 'Transaction monitoring', 'KYC/KYB'],
            ['finance'], current_title='Internal Control Officer')
        aml = next(r for r in results if r['job'].id == 'aml_analyst')
        self.assertTrue(aml['title_equivalent'])
        self.assertLessEqual(aml['score'], aml['job'].max_score_without_cert)

    def test_unknown_title_changes_nothing(self):
        plain = get_results_for_user(RO_SKILLS, ['finance'])
        unknown = get_results_for_user(RO_SKILLS, ['finance'], current_title='Astronaut')
        self.assertEqual([(r['job'].id, r['score']) for r in plain],
                         [(r['job'].id, r['score']) for r in unknown])


class SameTitleNoteTests(TestCase):
    def test_note_does_not_repeat_the_members_own_title(self):
        note = normalize_title('Compliance Officer')['note']
        self.assertEqual(note, '"Compliance Officer" is used in Canada too. Also search for AML Analyst.')

    def test_default_note_unchanged_for_other_titles(self):
        self.assertIn('is usually called', normalize_title('Relationship Officer')['note'])


class ProtectedTitleTests(TestCase):
    def test_protected_titles_get_respectful_notes(self):
        for title in ('Pharmacist', 'Architect', 'Veterinary Doctor'):
            note = normalize_title(title)['note']
            self.assertIn('protected title', note)
            self.assertNotIn('usually called', note)
        self.assertIn('protected', normalize_title('Physiotherapist')['note'])

    def test_same_title_says_so(self):
        self.assertEqual(normalize_title('Photographer')['note'], '"Photographer" is the same title in Canada.')


class NormalizeSkillsCacheTests(TestCase):
    def test_callers_get_their_own_list(self):
        from core.normalize import normalize_skills
        first = normalize_skills(['Excel'])
        first.append('Changed by caller')
        self.assertNotIn('Changed by caller', normalize_skills(['Excel']))

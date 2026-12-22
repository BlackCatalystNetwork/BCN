from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import normalize_skills, normalize_title

# Titles from the "where the new jobs will be" list (2026-10-23): title -> roles it must lead with.
EXPECTED = {
    'AI Governance Lead': ['ai_governance_analyst'],
    'AI Risk Manager': ['ai_governance_analyst', 'enterprise_risk_analyst'],
    'AI Security Architect': ['security_engineer', 'ai_evals_red_team'],
    'AI GRC Engineer': ['it_risk_grc_analyst', 'ai_governance_analyst'],
    'Agentic AI Security Engineer': ['security_engineer', 'ai_evals_red_team'],
    'AI Red Team Specialist': ['ai_evals_red_team'],
    'Responsible AI Specialist': ['ai_governance_analyst'],
    'AI Compliance Officer': ['ai_governance_analyst', 'compliance_officer'],
    'AI Assurance & Audit Manager': ['internal_auditor', 'it_risk_grc_analyst', 'ai_governance_analyst'],
    'AI Model Risk Manager': ['model_validation_analyst', 'ai_governance_analyst'],
    'AI Privacy Engineer': ['privacy_analyst'],
    'AI Third-Party Risk Manager': ['third_party_risk_analyst', 'ai_governance_analyst'],
    'AI Agent Governance Lead': ['ai_governance_analyst', 'it_risk_grc_analyst'],
    'Senior Fraud & AI Risk Analyst': ['fraud_analyst', 'ai_governance_analyst'],
    'Fraud and AI Risk Analyst': ['fraud_analyst', 'ai_governance_analyst'],
    'AI Safety & Evaluation Specialist': ['ai_evals_red_team', 'ai_safety_researcher'],
    'AI Governance & Policy Analyst': ['ai_policy_analyst', 'ai_governance_analyst'],
    'Security Architect': ['security_engineer'],
    'Cloud Security Engineer': ['security_engineer'],
    'Network Engineer': ['network_infrastructure'],
    'Infrastructure Engineer': ['network_infrastructure'],
    'Systems Administrator': ['network_infrastructure'],
    'Penetration Tester': ['cybersecurity_analyst'],
    'Product Manager': ['product_manager', 'product_owner'],  # own role since 2026-10-24
    'Marketing Manager': ['digital_marketing'],
    'Growth Marketer': ['digital_marketing'],
    'UI Designer': ['ux_designer'],
}


class AIGovernanceTitleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_titles_lead_with_the_right_roles(self):
        for title, expected in EXPECTED.items():
            eq = normalize_title(title)
            self.assertIsNotNone(eq, title)
            self.assertEqual(eq['job_ids'][:len(expected)], expected, title)

    def test_every_mapped_role_exists(self):
        ids = set(JobTitle.objects.values_list('id', flat=True))
        for title in EXPECTED:
            for job_id in normalize_title(title)['job_ids']:
                self.assertIn(job_id, ids, title)

    def test_security_architect_is_not_a_buildings_architect(self):
        self.assertNotIn('architect', normalize_title('Security Architect')['job_ids'])
        self.assertEqual(normalize_title('Architect')['job_ids'], ['architect'])

    def test_older_meanings_still_hold(self):
        # "Marketer" is field sales and "Risk Manager" is enterprise risk; the new phrases must not take them.
        self.assertEqual(normalize_title('Marketer')['job_ids'], ['sales_representative'])
        self.assertEqual(normalize_title('Risk Manager')['job_ids'][0], 'enterprise_risk_analyst')
        self.assertEqual(normalize_title('AI Product Manager')['job_ids'][0], 'ai_product_manager')
        self.assertEqual(normalize_title('SOC Analyst')['job_ids'][0], 'cybersecurity_analyst')
        self.assertEqual(normalize_title('IT Support Officer')['job_ids'], ['it_support'])


class SecurityAndInfrastructureRoleTests(TestCase):
    """Security Engineer / Architect and Network / Infrastructure roles (Banks, 2026-10-24)."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_security_engineer_gets_a_strong_match(self):
        results = {r['job'].id: r for r in get_results_for_user(
            ['Security architecture', 'AWS security', 'IAM', 'Firewalls', 'Threat modelling',
             'Python', 'Terraform', 'Prompt injection'], ['technology'])}
        self.assertIn('security_engineer', results)
        self.assertIn('AI security', results['security_engineer']['supporting_matched'])
        # CISSP is only preferred: the cap is 85, not 70
        self.assertEqual(results['security_engineer']['score'], 85)

    def test_network_admin_gets_a_strong_match(self):
        results = {r['job'].id: r for r in get_results_for_user(
            ['Cisco', 'Active Directory', 'Linux', 'Firewalls', 'VMware', 'Azure', 'Backups and disaster recovery'],
            ['technology'])}
        self.assertIn('network_infrastructure', results)
        self.assertEqual(results['network_infrastructure']['band'], 'strong')

    def test_ccna_lifts_the_cap(self):
        job = JobTitle.objects.get(id='network_infrastructure')
        r = score_match(['Cisco', 'Active Directory', 'Linux', 'Firewalls', 'VMware', 'CCNA'], job)
        self.assertFalse(r['cert_capped'])

    def test_call_routing_is_not_networking(self):
        job = JobTitle.objects.get(id='network_infrastructure')
        self.assertEqual(score_match(['Call routing', 'Switchboard'], job)['core_matched'], [])

    def test_disaster_recovery_still_counts_for_business_continuity(self):
        self.assertIn('Business continuity planning', normalize_skills(['Disaster recovery']))

    def test_no_cert_is_required(self):
        for job_id in ('security_engineer', 'network_infrastructure'):
            for cert in JobTitle.objects.get(id=job_id).missing_certifications:
                self.assertIn('(preferred)', cert)

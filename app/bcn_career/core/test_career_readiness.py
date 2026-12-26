from django.test import TestCase
from django.urls import reverse

class CareerReadinessTests(TestCase):
    def test_public_hub_and_existing_resources(self):
        response = self.client.get(reverse('career_readiness'))
        self.assertContains(response, 'Prepare for your job search in Canada')
        self.assertContains(response, 'No account needed')
        for name in ('job_titles', 'skills_by_role', 'resume_check', 'work_while_you_qualify', 'login'):
            self.assertContains(response, 'href="' + reverse(name) + '"')
        self.assertContains(response, 'BCN-job-tracker-template.xlsx')
        self.assertContains(response, 'jobbank.gc.ca/trend-analysis/search-wages')
        self.assertContains(response, 'antifraudcentre.ca/scams-fraudes/job-emploi-eng.htm')

    def test_ai_practice_resources(self):
        response = self.client.get(reverse('career_readiness'))
        self.assertContains(response, 'Practise with an AI assistant')
        self.assertContains(response, 'Ask one relevant question at a time')
        self.assertContains(response, 'Upload or paste the public job description')
        self.assertContains(response, 'rate it from 1 to 5')
        self.assertContains(response, 'Use any AI assistant you have handy.')
        for url in ('https://claude.ai/', 'https://gemini.google.com/', 'https://chatgpt.com/'):
            self.assertContains(response, 'href="' + url + '"')
        self.assertContains(response, 'BCN does not send your career report to them.')

    def test_linked_and_discoverable(self):
        path = reverse('career_readiness')
        for page in ('landing', 'before_you_arrive'):
            self.assertContains(self.client.get(reverse(page)), 'href="' + path + '"')
        self.assertContains(self.client.get(reverse('sitemap')), path)
        self.assertContains(self.client.get(reverse('llms_txt')), path)

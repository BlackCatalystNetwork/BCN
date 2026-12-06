from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .context_processors import website_links


class WebsiteLinksTests(SimpleTestCase):
    @override_settings(NEW_WEBSITE_LIVE=True, WEBSITE_URL='https://blackcatalystnetwork.ca')
    def test_footer_skips_the_hidden_employers_page(self):
        # For employers is off the website until the business plan is final (Banks, 2026-12-05).
        hrefs = [href for href, _ in website_links()]
        self.assertNotIn('https://blackcatalystnetwork.ca/employers/', hrefs)
        self.assertIn('https://blackcatalystnetwork.ca/contact/', hrefs)

    @override_settings(NEW_WEBSITE_LIVE=True, WEBSITE_URL='https://blackcatalystnetwork.ca')
    def test_footer_matches_the_website_menu(self):
        # Same links as the website's footer (src/site.config.ts): Webinars and Guides included.
        hrefs = [href for href, _ in website_links()]
        for path in ('/resources/', '/webinars/', '/resources/#guides', '/our-story/', '/contact/'):
            self.assertIn('https://blackcatalystnetwork.ca' + path, hrefs)


class ToolGuideLinksTests(TestCase):
    """The free tools link back to the matching website guides (SEO audit, Banks 2026-12-06)."""

    @override_settings(WEBSITE_URL='https://blackcatalystnetwork.ca')
    def test_resume_check_and_job_titles_link_the_resume_guide(self):
        guide = 'https://blackcatalystnetwork.ca/resources/how-to-convert-your-nigerian-resume-to-canadian-format/'
        for name in ('resume_check', 'job_titles'):
            self.assertContains(self.client.get(reverse(name)), guide)
        self.assertContains(self.client.get(reverse('resume_check')),
                            'https://blackcatalystnetwork.ca/resources/choose-an-ai-tool-for-your-resume/')

    def test_page_titles_are_sentence_case(self):
        for name, title in (('landing', 'See where your skills stand in Canada'),
                            ('employer_directory', 'Hiring across Canada: employer directory'),
                            ('login', 'Sign in |')):
            self.assertContains(self.client.get(reverse(name)), title)

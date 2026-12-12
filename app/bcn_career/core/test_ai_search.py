"""Search engines and AI tools (Banks, 2026-11-22, Granola AEO playbook check): the app's free tools say they
are free in their schema, llms.txt lists them, job title pages answer their question in FAQ schema, the
sitemap carries dates, and no page title uses the old "Career Assessment" name."""
import json
import re

from django.test import TestCase

from .faq import FREE_TOOLS
from .titles import entries


def ld_blocks(html):
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


class FreeToolSchemaTests(TestCase):
    def tool(self, path):
        return [b for b in ld_blocks(self.client.get(path).content.decode()) if b.get('@type') == 'WebApplication']

    def test_landing_and_resume_check_say_they_are_free(self):
        for path in ('/', '/careers/resume-check/'):
            [app] = self.tool(path)
            self.assertIs(app['isAccessibleForFree'], True, path)
            self.assertEqual(app['offers']['price'], '0', path)
            self.assertTrue(app['url'].endswith(path), path)

    def test_job_title_page_faq_matches_what_the_page_shows(self):
        entry = entries()[0]
        html = self.client.get(f"/careers/job-titles/{entry['slug']}/").content.decode()
        [faq] = [b for b in ld_blocks(html) if b.get('@type') == 'FAQPage']
        q = faq['mainEntity'][0]
        self.assertEqual(q['name'], f"What is {entry['name']} called in Canada?")
        self.assertIn(entry['canadian_title'].split()[0], q['acceptedAnswer']['text'])


class LlmsTxtTests(TestCase):
    def test_lists_every_free_tool_and_stays_plain_text(self):
        r = self.client.get('/llms.txt')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r['Content-Type'].startswith('text/plain'))
        body = r.content.decode()
        for name, _ in FREE_TOOLS.values():
            self.assertIn(name, body)
        for path in ('/careers/resume-check/', '/careers/job-titles/', '/careers/resume-template/'):
            self.assertIn(path, body)
        self.assertNotIn('&#x27;', body)  # not HTML-escaped

    def test_follows_the_public_rules(self):
        body = self.client.get('/llms.txt').content.decode()
        self.assertNotRegex(body, r'403-889|PMB 92768|flat fee|Accelerator|\$\d')

    def test_every_link_in_it_works(self):
        body = self.client.get('/llms.txt').content.decode()
        for path in re.findall(r'\]\(https://[^/)]+(/[^)]*)\)', body):
            if 'blackcatalystnetwork.ca/' in path:
                continue
            self.assertIn(self.client.get(path).status_code, (200,), path)


class SitemapDateTests(TestCase):
    def test_every_url_has_a_date(self):
        body = self.client.get('/sitemap.xml').content.decode()
        urls = re.findall(r'<url>(.*?)</url>', body)
        self.assertGreater(len(urls), 5)
        for url in urls:
            self.assertRegex(url, r'<lastmod>\d{4}-\d{2}-\d{2}</lastmod>', url)


class AppNameTests(TestCase):
    def test_no_page_uses_the_old_name(self):
        for path in ('/', '/login/', '/signup/', '/privacy/', '/terms/', '/careers/does-not-exist/'):
            self.assertNotIn('Career Assessment', self.client.get(path).content.decode(), path)


class OneBcnTests(TestCase):
    """Banks, 2026-11-29: the app describes BCN the way the website does, and sign-up and sign-in stay out of search."""

    def test_organization_is_the_website_organization(self):
        from django.conf import settings
        website = settings.WEBSITE_URL.rstrip('/') + '/'
        graph = ld_blocks(self.client.get('/').content.decode())[0]['@graph']
        org, site = graph
        self.assertEqual((org['@id'], org['url']), (website + '#organization', website))
        self.assertIn('Job seekers never pay.', org['description'])
        self.assertNotIn('BCN Talent', org['description'])  # For employers is hidden on the website (Banks, 2026-12-05)
        self.assertEqual(site['name'], 'BCN career app')
        self.assertEqual(site['publisher']['@id'], org['@id'])
        [tool] = [b for b in ld_blocks(self.client.get('/careers/resume-check/').content.decode()) if b.get('@type') == 'WebApplication']
        self.assertEqual(tool['publisher']['@id'], org['@id'])

    def test_sign_up_and_sign_in_are_noindex(self):
        for path in ('/signup/', '/login/'):
            self.assertContains(self.client.get(path), '<meta name="robots" content="noindex, nofollow">', msg_prefix=path)
        self.assertNotContains(self.client.get('/'), 'noindex')

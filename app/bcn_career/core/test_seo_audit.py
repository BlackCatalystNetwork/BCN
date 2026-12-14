"""Technical SEO audit fixes (Banks, 2026-12-14): honest sitemap dates, password and suggest pages
out of search, page-specific social titles, filtered directory pages out of the index, breadcrumbs on
the tool index pages, and a feedback button that covers less of a phone screen."""
import json
import re
from datetime import date

from django.core.management import call_command
from django.test import TestCase

from .views import QUALIFY_PAGES_LASTMOD, ROLE_PAGES_LASTMOD, SITEMAP_LASTMOD, TITLE_PAGES_LASTMOD


def ld_types(html):
    out = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        data = json.loads(block)
        out.append(data.get('@type'))
    return out


class SitemapDateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_lastmod_is_the_recorded_content_date_not_the_deploy_date(self):
        body = self.client.get('/sitemap.xml').content.decode()
        pairs = re.findall(r'<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>', body)
        self.assertGreater(len(pairs), 300)
        recorded = set(SITEMAP_LASTMOD.values()) | {TITLE_PAGES_LASTMOD, ROLE_PAGES_LASTMOD,
                                                    QUALIFY_PAGES_LASTMOD}
        for loc, lastmod in pairs:
            self.assertIn(lastmod, recorded, loc)
            self.assertLessEqual(lastmod, date.today().isoformat(), loc)
        by_path = {loc.split('8000')[-1].split('.ca')[-1]: lastmod for loc, lastmod in pairs}
        self.assertEqual(by_path['/careers/hiring-from-canada/'], SITEMAP_LASTMOD['hiring_from_canada'])
        self.assertEqual(by_path['/careers/resume-check/'], SITEMAP_LASTMOD['resume_check'])


class OutOfSearchTests(TestCase):
    def test_password_and_suggest_pages_are_noindex(self):
        for path in ('/forgot-password/', '/careers/hiring-across-canada/suggest/'):
            self.assertContains(self.client.get(path), '<meta name="robots" content="noindex',
                                msg_prefix=path)

    def test_robots_lets_crawlers_see_the_noindex_but_keeps_reset_tokens_out(self):
        body = self.client.get('/robots.txt').content.decode()
        self.assertNotIn('Disallow: /forgot-password/', body)
        self.assertNotIn('Disallow: /careers/hiring-across-canada/suggest/', body)
        self.assertIn('Disallow: /reset/', body)


class SocialTitleTests(TestCase):
    def test_homepage_and_legal_pages_have_their_own_social_title(self):
        cases = {'/': 'See where your skills stand in Canada',
                 '/privacy/': 'Privacy policy', '/terms/': 'Terms of use'}
        for path, words in cases.items():
            html = self.client.get(path).content.decode()
            og = re.search(r'<meta property="og:title" content="([^"]*)"', html).group(1)
            self.assertIn(words, og, path)
            self.assertNotEqual(og, 'BCN career app | Black Catalyst Network', path)


class DirectoryIndexingTests(TestCase):
    def test_filtered_directory_pages_are_noindex_and_canonical_to_the_list(self):
        for query in ('?province=ON', '?q=nurse', '?sort=az', '?view=hiring', '?page=2',
                      '?sector=Finance', '?kind=G', '?area=tech'):
            r = self.client.get('/careers/hiring-across-canada/' + query)
            self.assertContains(r, '<meta name="robots" content="noindex, follow">', msg_prefix=query)
            self.assertContains(r, '/careers/hiring-across-canada/">', msg_prefix=query)

    def test_plain_directory_stays_indexable(self):
        self.assertNotContains(self.client.get('/careers/hiring-across-canada/'), 'noindex')


class BreadcrumbTests(TestCase):
    def test_tool_index_pages_carry_breadcrumbs(self):
        for path in ('/careers/emerging/', '/careers/job-titles/', '/careers/skills/',
                     '/careers/work-while-you-qualify/', '/careers/resume-template/',
                     '/careers/resume-check/', '/careers/hiring-from-canada/',
                     '/careers/hiring-across-canada/'):
            html = self.client.get(path).content.decode()
            self.assertIn('BreadcrumbList', ld_types(html), path)


class FeedbackButtonTests(TestCase):
    def test_small_circle_on_phones_above_the_safe_area(self):
        html = self.client.get('/').content.decode()
        self.assertIn('bottom-[max(1rem,env(safe-area-inset-bottom))]', html)
        self.assertIn('h-11 w-11 sm:h-auto sm:w-auto', html)
        self.assertIn('aria-label="Give feedback"', html)

"""Technical SEO sprint (Banks, 2026-12-14): the "Before you arrive" page, page titles and descriptions,
breadcrumbs, llms.txt, and the privacy-safe counts of where visits come from and how many sign-ups reach a
career report. Every public page in the sitemap keeps a unique title that fits in search results."""
import html as htmllib
import json
import re

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .before_you_arrive import IRCC_URL, PRE_ARRIVAL_FAQ, STAGES, TOOLS
from .faq import LANDING_FAQ, SEO_TITLE_MAX
from .funnel import funnel
from .middleware import visit_source
from .models import GapReport, Profile, SkillProfile, VisitSourceDaily

HUB = '/careers/before-you-arrive/'


def ld_blocks(html):
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def title_of(html):
    return htmllib.unescape(re.search(r'<title>(.*?)</title>', html, re.S).group(1).strip())


def description_of(html):
    return htmllib.unescape(re.search(r'<meta name="description" content="(.*?)">', html, re.S).group(1).strip())


class BeforeYouArriveTests(TestCase):
    def test_public_without_an_account_and_in_the_sitemap_and_llms_txt(self):
        r = self.client.get(HUB)
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('noindex', r.content.decode())
        self.assertIn(HUB, self.client.get('/sitemap.xml').content.decode())
        self.assertIn(HUB, self.client.get('/llms.txt').content.decode())

    def test_has_its_own_share_image_and_other_pages_keep_the_default(self):
        from pathlib import Path
        from PIL import Image
        html = self.client.get(HUB).content.decode()
        self.assertRegex(html, r'property="og:image" content="https?://[^"]+/static/images/og-before-you-arrive\.png"')
        self.assertNotIn('content="Black Catalyst Network logo"', html)
        self.assertIn('/static/images/og-career-app.png"', self.client.get('/').content.decode())
        img = Image.open(Path(__file__).resolve().parent.parent / 'static/images/og-before-you-arrive.png')
        self.assertEqual(img.size, (1200, 630))

    def test_links_every_existing_tool_and_each_link_works(self):
        html = self.client.get(HUB).content.decode()
        for name, label, _ in TOOLS:
            self.assertIn(f'href="{reverse(name)}"', html, name)
            self.assertIn(self.client.get(reverse(name)).status_code, (200,), name)
        self.assertIn(reverse('register'), html)
        self.assertIn(IRCC_URL, html)
        for heading, _ in STAGES:
            self.assertIn(heading, html)

    def test_faq_schema_matches_the_visible_questions(self):
        html = self.client.get(HUB).content.decode()
        [faq] = [b for b in ld_blocks(html) if b.get('@type') == 'FAQPage']
        self.assertEqual([(q['name'], q['acceptedAnswer']['text']) for q in faq['mainEntity']], PRE_ARRIVAL_FAQ)
        for question, _ in PRE_ARRIVAL_FAQ:
            self.assertIn(question, html)

    def test_answers_the_newcomer_questions_without_promises_or_immigration_advice(self):
        text = ' '.join(q + ' ' + a for q, a in PRE_ARRIVAL_FAQ + LANDING_FAQ)
        for question in ('before I move', 'international experience', 'free', 'Canadian work experience',
                         'account', 'guarantee'):
            self.assertIn(question.lower(), text.lower())
        self.assertNotRegex(text, r'\$\d|\d+%|flat fee|we will get you|guaranteed job')
        visa = dict(PRE_ARRIVAL_FAQ)['Does BCN help with visas or work permits?']
        self.assertTrue(visa.startswith('No.'))

    def test_homepage_and_footer_link_the_page(self):
        html = self.client.get('/').content.decode()
        self.assertIn(f'href="{HUB}"', html)
        self.assertIn('planning to move', description_of(html).lower() + html.lower())
        self.assertIn(f'href="{HUB}"', self.client.get('/privacy/').content.decode())  # footer


class PageTitleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def sitemap_paths(self):
        body = self.client.get('/sitemap.xml').content.decode()
        return [re.sub(r'^https?://[^/]+', '', u) for u in re.findall(r'<loc>(.*?)</loc>', body)]

    def test_every_sitemap_page_has_a_unique_title_that_fits_in_search_results(self):
        seen, problems = {}, []
        descriptions = {}
        for path in self.sitemap_paths():
            r = self.client.get(path)
            if r.status_code != 200:
                problems.append(f'{path}: {r.status_code}')
                continue
            html = r.content.decode()
            title = title_of(html)
            if len(title) > SEO_TITLE_MAX:
                problems.append(f'{path}: title is {len(title)} characters')
            if title in seen:
                problems.append(f'{path}: same title as {seen[title]}')
            seen[title] = path
            description = description_of(html)
            if description in descriptions:
                problems.append(f'{path}: same description as {descriptions[description]}')
            descriptions[description] = path
            if len(re.findall(r'<h1[\s>]', html)) != 1:
                problems.append(f'{path}: needs exactly one h1')
        self.maxDiff = None
        self.assertEqual(problems, [])

    def test_detail_pages_carry_breadcrumbs_back_to_their_list(self):
        for path in self.sitemap_paths():
            if path.count('/') < 4:  # list pages: /careers/<tool>/
                continue
            crumbs = [b for b in ld_blocks(self.client.get(path).content.decode()) if b.get('@type') == 'BreadcrumbList']
            self.assertEqual(len(crumbs), 1, path)
            items = crumbs[0]['itemListElement']
            self.assertTrue(items[-1]['item'].endswith(path), path)
            self.assertEqual(self.client.get(re.sub(r'^https?://[^/]+', '', items[1]['item'])).status_code, 200, path)

    def test_no_sitemap_page_is_an_orphan(self):
        """Every public page is linked from at least one other public page, not only the sitemap."""
        paths = self.sitemap_paths()
        linked = set()
        for path in paths:
            linked.update(re.findall(r'href="(/[^"#?]*)', self.client.get(path).content.decode()))
        self.assertEqual([p for p in paths if p not in linked and p != '/'], [])


class VisitSourceTests(TestCase):
    def test_kinds_of_source(self):
        cases = {
            'https://www.google.com/': 'search', 'https://www.google.com.ng/': 'search', 'https://google.ca/': 'search',
            'https://www.bing.com/search?q=x': 'search', 'https://duckduckgo.com/': 'search',
            'https://blackcatalystnetwork.ca/resources/': 'bcn_website', 'https://www.linkedin.com/feed/': 'social',
            'https://l.facebook.com/': 'social', 'https://t.co/abc': 'social', 'https://chatgpt.com/': 'ai',
            'https://gemini.google.com/app': 'ai', 'https://example.org/page': 'other',
            'https://careers.blackcatalystnetwork.ca/results/': None, '': None, None: None, 'not a url': None,
        }
        for referer, kind in cases.items():
            self.assertEqual(visit_source(referer, 'careers.blackcatalystnetwork.ca'), kind, referer)

    def test_counts_only_the_kind_of_source_never_the_address(self):
        self.client.get(HUB, HTTP_REFERER='https://www.google.com/search?q=secret+words')
        self.client.get(HUB, HTTP_REFERER='https://www.google.com/')
        self.client.get(HUB)  # no referrer: not a source
        self.client.get(HUB, HTTP_REFERER='http://testserver/')  # a page of the app itself
        [row] = VisitSourceDaily.objects.all()
        self.assertEqual((row.path, row.source, row.count), (HUB, 'search', 2))
        fields = {f.name for f in VisitSourceDaily._meta.get_fields()}
        self.assertEqual(fields, {'id', 'path', 'date', 'source', 'count'})

    def test_missing_pages_and_posts_are_not_counted(self):
        self.client.get('/no-such-page/', HTTP_REFERER='https://www.google.com/')
        self.client.post('/login/', HTTP_REFERER='https://www.google.com/')
        self.assertFalse(VisitSourceDaily.objects.exists())


class FunnelTests(TestCase):
    def member(self, email, stage, started=False, completed=False):
        user = User.objects.create_user(email, email, 'x-Strong-pass-1')
        Profile.objects.create(user=user, journey_stage=stage)
        if started or completed:
            sp = SkillProfile.objects.create(user=user, source='manual_entry', extracted_skills=['Excel'])
            if completed:
                GapReport.objects.create(user=user, skill_profile=sp, results=[])
        return user

    def test_counts_by_journey_stage_and_step(self):
        self.member('a@example.com', 'pre_arrival', completed=True)
        self.member('b@example.com', 'pre_arrival', started=True)
        self.member('c@example.com', 'pre_arrival')
        self.member('d@example.com', 'been_here', completed=True)
        self.member('e@example.com', '')
        f = funnel(30)
        rows = {r['stage']: r for r in f['rows']}
        self.assertEqual({k: rows['pre_arrival'][k] for k in ('signed_up', 'chose_stage', 'started', 'completed')},
                         {'signed_up': 3, 'chose_stage': 3, 'started': 2, 'completed': 1})
        self.assertEqual(rows['']['chose_stage'], 0)
        self.assertEqual(f['total'], {'signed_up': 5, 'chose_stage': 4, 'started': 3, 'completed': 2})

    def test_admin_page_shows_totals_only(self):
        self.member('a@example.com', 'pre_arrival', completed=True)
        admin = User.objects.create_superuser('boss@example.com', 'boss@example.com', 'x-Strong-pass-1')
        self.client.force_login(admin)
        r = self.client.get('/admin/core/pageviewdaily/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('Got a career report', html)
        self.assertNotIn('a@example.com', html)

class GuideCrossLinkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_mapped_roles_link_to_relevant_website_guides(self):
        from .career_paths import CAREER_PATHS
        from .role_guide_links import ADDITIONAL_GUIDES
        from .skills_by_role import role_slug
        from django.conf import settings
        pairs = [(role, path['source']['guide']) for path in CAREER_PATHS
                 for role in path['app_role_ids'][:1]]
        pairs += [(role, path) for role, guides in ADDITIONAL_GUIDES.items() for _, path in guides]
        for role, path in pairs:
            response = self.client.get(reverse('role_skills', args=[role_slug(role)]))
            self.assertContains(response, settings.WEBSITE_URL.rstrip('/') + path)

    def test_tools_explain_their_purpose_and_link_to_website_guides(self):
        from django.conf import settings
        base = settings.WEBSITE_URL.rstrip('/')
        self.assertContains(self.client.get(reverse('resume_check')), base + '/tools/canadian-resume-checker/')
        self.assertContains(self.client.get(reverse('job_titles')), base + '/tools/canadian-job-titles-lookup/')

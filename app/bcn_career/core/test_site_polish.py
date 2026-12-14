from django.core.management import call_command
from django.test import TestCase, override_settings

from .emerging import CAREER_US_TITLES, EMERGING, STARTING_POINT
from .us_titles import US_TITLES


class EmergingCardFixesTests(TestCase):
    """Tester findings, 2026-10-22: copied or wrong US titles on the Emerging careers page."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def card(self, html, name):
        start = html.index(f'>{name}</h3>')
        return html[start:html.index('</h3>', html.index('</div>', start))]

    def test_every_card_has_us_titles(self):
        html = self.client.get('/careers/emerging/').content.decode()
        self.assertEqual(html.count('US job titles:'), len(EMERGING))

    def test_data_center_technician_is_not_a_copy_of_it_support(self):
        dc = CAREER_US_TITLES['Data Center Technician']
        self.assertNotEqual(dc, US_TITLES['it_support'])
        self.assertIn('Data Center Technician', dc)
        card = self.card(self.client.get('/careers/emerging/').content.decode(), 'Data Center Technician')
        self.assertNotIn('Help Desk Technician', card)
        self.assertIn('Starting point in the BCN app:', card)
        self.assertIn('href="/careers/skills/it-support/"', card)
        self.assertIn('IT Support / Desktop Analyst skills', card)

    def test_psychiatric_np_is_not_listed_as_rn(self):
        card = self.card(self.client.get('/careers/emerging/').content.decode(), 'Psychiatric Nurse Practitioner')
        self.assertIn('Psychiatric-Mental Health Nurse Practitioner (PMHNP)', card)
        self.assertNotIn('US job titles:</span> Registered Nurse', card)
        self.assertIn('Starting point in the BCN app:', card)
        self.assertIn('href="/careers/skills/registered-nurse/"', card)
        self.assertIn('Registered Nurse (RN) skills', card)

    def test_founder_has_us_titles(self):
        card = self.card(self.client.get('/careers/emerging/').content.decode(), 'Founder')
        self.assertIn('US job titles:</span> Founder, Co-Founder', card)

    def test_overrides_and_starting_points_name_real_cards(self):
        names = {e[0] for e in EMERGING}
        self.assertLessEqual(set(CAREER_US_TITLES) | STARTING_POINT, names)

    def test_no_two_cards_share_the_same_us_titles(self):
        seen = {}
        for name, *_rest in EMERGING:
            role = _rest[3]
            titles = tuple(CAREER_US_TITLES.get(name) or US_TITLES.get(role, []))
            self.assertNotIn(titles, seen, f'{name} copies {seen.get(titles)}')
            seen[titles] = name


@override_settings(SITE_URL='https://careers.example.ca/')
class SitePolishTests(TestCase):
    def test_head_has_favicon_description_canonical_and_og(self):
        html = self.client.get('/careers/emerging/').content.decode()
        self.assertIn('rel="icon" href="/static/favicon.ico"', html)
        self.assertIn('rel="apple-touch-icon"', html)
        self.assertIn('<link rel="canonical" href="https://careers.example.ca/careers/emerging/">', html)
        self.assertIn('property="og:url" content="https://careers.example.ca/careers/emerging/"', html)
        self.assertIn('property="og:image" content="https://careers.example.ca/static/images/og-image.png"', html)
        self.assertIn('property="og:title" content="Emerging careers | Black Catalyst Network"', html)
        self.assertIn('name="description" content="Newer and fast-growing careers', html)
        self.assertNotIn('AI-powered career readiness tool', html)

    def test_canonical_ignores_the_host_header(self):
        html = self.client.get('/', HTTP_HOST='localhost').content.decode()
        self.assertIn('<link rel="canonical" href="https://careers.example.ca/">', html)
        # The homepage has its own description since the AEO/SEO handover (2026-10-24)
        self.assertIn('name="description" content="Find Canadian jobs that match your international experience.', html)

    def test_robots_txt(self):
        r = self.client.get('/robots.txt')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r['Content-Type'].startswith('text/plain'))
        body = r.content.decode()
        for path in ('/admin/', '/talent/', '/profile/', '/results/', '/network/', '/api/'):
            self.assertIn(f'Disallow: {path}\n', body)
        self.assertNotIn('Disallow: /\n', body)
        self.assertIn('Sitemap: https://careers.example.ca/sitemap.xml', body)

    def test_sitemap_lists_only_public_pages(self):
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r['Content-Type'].startswith('application/xml'))
        body = r.content.decode()
        self.assertTrue(body.startswith('<?xml'))
        for path in ('/', '/careers/emerging/', '/privacy/', '/terms/'):
            self.assertIn(f'<loc>https://careers.example.ca{path}</loc>', body)
        # Sign-up and sign-in pages stay out (AEO/SEO handover, 2026-10-24)
        for path in ('/signup/', '/login/', '/profile/', '/results/', '/network/', '/admin/'):
            self.assertNotIn(path, body)
        for path in ('/', '/careers/emerging/', '/privacy/', '/terms/', '/signup/', '/login/'):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_favicon_ico_redirects_to_static_file(self):
        r = self.client.get('/favicon.ico')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], '/static/favicon.ico')

    @override_settings(DEBUG=False)
    def test_branded_404(self):
        r = self.client.get('/no-such-page/')
        self.assertEqual(r.status_code, 404)
        html = r.content.decode()
        self.assertIn("We couldn't find that page", html)
        self.assertIn('Black Catalyst Network', html)
        self.assertIn('href="/careers/emerging/"', html)
        self.assertIn('noindex', html)

    def test_500_page_renders_without_a_request(self):
        from django.template import loader
        html = loader.get_template('500.html').render()
        self.assertIn('Something went wrong on our side', html)


class CritiqueCopyTests(TestCase):
    """Copy and design critique (2026-10-22): audience line, privacy notes, steps, emerging layout."""

    def setUp(self):
        call_command('seed_jobs', verbosity=0)

    def test_landing_says_who_it_is_for_and_how_it_works(self):
        html = self.client.get('/').content.decode()
        self.assertIn('Share your experience', html)
        self.assertIn('Sample result', html)
        self.assertNotIn('3,000', html)

    def test_register_keeps_city_and_country(self):
        html = self.client.get('/signup/').content.decode()
        self.assertIn('Create your account', html)
        self.assertIn('name="city"', html)
        self.assertIn('name="country"', html)
        self.assertNotIn('3,000', html)

    def test_emerging_grouped_with_repeated_cta(self):
        from .emerging import EMERGING, GROUPS
        grouped = [n for _, names in GROUPS for n in names]
        self.assertEqual(sorted(grouped), sorted(e[0] for e in EMERGING))
        html = self.client.get('/careers/emerging/').content.decode()
        self.assertIn('Emerging careers', html)
        for g, _ in GROUPS:
            self.assertIn(g, html)
        self.assertIn('Find my matches', html)

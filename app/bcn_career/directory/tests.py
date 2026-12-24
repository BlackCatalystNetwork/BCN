"""Hiring across Canada: the employer directory and its "Suggest a company" review queue (Banks, 2026-11-17)."""
from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .admin import DirectoryEmployerAdmin, list_on_page
from .importer import DATA_FILE, import_list, load
from .models import UNCHECKED_INDUSTRY, DirectoryEmployer, norm_name

LIST = reverse('employer_directory')
SUGGEST = reverse('directory_suggest')


def entry(name, **kw):
    e = {'n': name, 'g': 'P', 'sec': 'Finance and insurance', 'i': 'Credit unions', 'l': 'Red Deer, AB',
         'p': ['AB'], 'd': '', 'w': '', 't': ['fin', 'admin'], 'u': None, 'o': 0, 'r': 0, 'z': '',
         'rem': False, 'cpg': False, 's': ''}
    e.update(kw)
    return e


def suggestion(**kw):
    data = {'name': 'Prairie Books Co', 'website': 'https://prairiebooks.ca', 'city': 'Lethbridge',
            'province': 'AB', 'areas': ['admin'], 'note': 'They hire bookkeepers'}
    data.update(kw)
    return data


class ImportTests(TestCase):
    def test_list_file_loads_and_never_includes_western_financial(self):
        entries = load(DATA_FILE)
        self.assertGreater(len(entries), 20000)
        counts = import_list(entries[:500] + [entry('Western Financial Group Inc.')])
        self.assertGreater(counts['added'], 400)
        self.assertFalse(DirectoryEmployer.objects.filter(name__icontains='western financial').exists())

    def test_re_running_adds_nothing_and_updates_changes(self):
        import_list([entry('Alpha Credit Union'), entry('Beta Ltd')])
        self.assertEqual(import_list([entry('Alpha Credit Union'), entry('Beta Ltd')]),
                         {'added': 0, 'updated': 0, 'dropped': 0, 'skipped': 0})
        counts = import_list([entry('Alpha Credit Union', o=3)])
        self.assertEqual((counts['updated'], counts['dropped']), (1, 1))
        self.assertEqual(DirectoryEmployer.objects.get(name='Beta Ltd').status, 'dropped')
        import_list([entry('Alpha Credit Union', o=3), entry('Beta Ltd')])
        self.assertEqual(DirectoryEmployer.objects.get(name='Beta Ltd').status, 'listed')

    def test_import_leaves_suggestions_and_hidden_rows_alone(self):
        import_list([entry('Alpha Credit Union')])
        DirectoryEmployer.objects.filter(name='Alpha Credit Union').update(status='rejected')
        DirectoryEmployer.objects.create(name='Gamma Inc', origin='suggested', status='pending', provinces=',AB,')
        import_list([entry('Alpha Credit Union', o=2)])
        self.assertEqual(DirectoryEmployer.objects.get(name='Alpha Credit Union').status, 'rejected')
        self.assertEqual(DirectoryEmployer.objects.get(name='Gamma Inc').status, 'pending')

    def test_unknown_industry_placeholder_is_labelled_not_wholesale(self):
        # Dec 23, 2026 audit: 17,166 public-record entries sat under wholesale only because
        # their industry was unknown. They must import as "Industry not yet checked" with
        # no sales/logistics tags, while a licence-verified wholesaler keeps its label.
        import_list([
            entry('Mystery Tech Inc', sec='Wholesale trade', i='Miscellaneous merchant wholesalers',
                  t=['sales', 'logi'],
                  d='Major importer in 2024 (Canadian Importers Database). '
                    'Industry not known; listed under wholesale for now.'),
            entry('Real Wholesaler Inc', sec='Wholesale trade', i='Miscellaneous merchant wholesalers',
                  t=['sales', 'logi'], d='City business licence: wholesaler'),
        ])
        mystery = DirectoryEmployer.objects.get(name='Mystery Tech Inc')
        self.assertEqual((mystery.sector, mystery.industry), (UNCHECKED_INDUSTRY, UNCHECKED_INDUSTRY))
        self.assertEqual(mystery.areas, '')
        self.assertNotIn('wholesale', mystery.description)
        real = DirectoryEmployer.objects.get(name='Real Wholesaler Inc')
        self.assertEqual((real.sector, real.industry),
                         ('Wholesale trade', 'Miscellaneous merchant wholesalers'))

    def test_list_file_has_no_wholesale_placeholder_left(self):
        entries = load(DATA_FILE)
        placeholder = [e for e in entries if e.get('i') == 'Miscellaneous merchant wholesalers'
                       and 'City business licence' not in (e.get('d') or '')]
        self.assertEqual(placeholder, [])
        unchecked = [e for e in entries if e.get('sec') == UNCHECKED_INDUSTRY]
        self.assertGreater(len(unchecked), 15000)
        self.assertTrue(all('sales' not in (e.get('t') or []) and 'logi' not in (e.get('t') or [])
                            for e in unchecked))

    def test_job_boards_and_aggregators_are_never_listed(self):
        # Dec 23, 2026: Talent.com (a job-search aggregator, like Indeed) sat in the list as
        # an unchecked wholesaler, and Matcha.fm is a job-matching service. The directory
        # lists employers, so boards stay out even if a future list file re-adds them.
        # Unrelated names and staffing agencies are not caught.
        entries = load(DATA_FILE)
        self.assertFalse([e for e in entries
                          if e['n'].strip().lower() in ('talent.com inc.', 'matcha.fm')])
        import_list([entry('TALENT.COM INC.'), entry('Matcha.fm'), entry('Indeed Canada'),
                     entry('INDEED ALBERTA CORP.'), entry('Randstad Canada')])
        listed = set(DirectoryEmployer.objects.values_list('name', flat=True))
        self.assertEqual(listed, {'INDEED ALBERTA CORP.', 'Randstad Canada'})

    def test_only_web_links_are_kept(self):
        import_list([entry('Alpha', u='javascript:alert(1)'), entry('Beta', u='https://beta.ca/careers')])
        self.assertEqual(DirectoryEmployer.objects.get(name='Alpha').careers_url, '')
        self.assertEqual(DirectoryEmployer.objects.get(name='Beta').careers_url, 'https://beta.ca/careers')


class DirectoryPageTests(TestCase):
    def setUp(self):
        import_list([
            entry('Alpha Credit Union', o=4, u='https://alpha.ca/careers', z='S'),
            entry('Beta Mining', l='Yellowknife, NT', p=['NT'], t=['mine'], g='A', u='https://beta.ca/jobs'),
            entry('Gamma Remote', rem=True, p=['ON'], l='Toronto, ON', t=['tech'], u='https://gamma.io/careers'),
            entry('Delta Farms', l='Steinbach, MB', p=['MB'], t=['farm']),
        ])
        DirectoryEmployer.objects.create(name='Pending Co', origin='suggested', status='pending', provinces=',AB,')

    def test_public_page_shows_listed_employers_only(self):
        r = self.client.get(LIST)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Hiring across Canada')
        self.assertContains(r, 'Alpha Credit Union')
        self.assertNotContains(r, 'Pending Co')
        self.assertContains(r, 'https://alpha.ca/careers')
        self.assertContains(r, 'Open Government Licence')

    def test_employers_without_a_careers_page_stay_hidden(self):
        # Banks, 2026-12-24: only companies with a careers page show; the rest stay in the data
        self.assertTrue(DirectoryEmployer.objects.filter(name='Delta Farms', status='listed').exists())
        self.assertNotContains(self.client.get(LIST), 'Delta Farms')
        self.assertNotContains(self.client.get(LIST, {'q': 'steinbach'}), 'Delta Farms')
        self.assertContains(self.client.get(LIST), 'of 3 employers')

    def test_filters(self):
        self.assertNotContains(self.client.get(LIST, {'province': 'ON'}), 'Alpha Credit Union')
        self.assertContains(self.client.get(LIST, {'province': 'REM'}), 'Gamma Remote')
        r = self.client.get(LIST, {'view': 'rural'})
        self.assertContains(r, 'Beta Mining')
        self.assertNotContains(r, 'Gamma Remote')
        r = self.client.get(LIST, {'view': 'hiring'})
        self.assertContains(r, 'Alpha Credit Union')
        self.assertNotContains(r, 'Beta Mining')
        self.assertContains(self.client.get(LIST, {'q': 'yellowknife'}), 'Beta Mining')
        self.assertNotContains(self.client.get(LIST, {'area': 'tech'}), 'Beta Mining')
        self.assertContains(self.client.get(LIST, {'kind': 'A'}), 'Beta Mining')

    def test_unchecked_industry_filter_search_and_note(self):
        import_list([entry('Alpha Credit Union', u='https://alpha.ca/careers'),
                     entry('Mystery Tech Inc', sec=UNCHECKED_INDUSTRY, i=UNCHECKED_INDUSTRY, t=[],
                           d='Federally incorporated. Industry not yet checked.',
                           u='https://mystery.ca/careers')])
        # Search by name still finds it; the industry filter groups it honestly, last.
        self.assertContains(self.client.get(LIST, {'q': 'mystery'}), 'Mystery Tech Inc')
        r = self.client.get(LIST, {'sector': UNCHECKED_INDUSTRY})
        self.assertContains(r, 'Mystery Tech Inc')
        self.assertContains(r, 'we have not checked their industry yet')
        self.assertNotContains(self.client.get(LIST, {'sector': 'Wholesale trade'}), 'Mystery Tech Inc')
        self.assertNotContains(self.client.get(LIST, {'area': 'sales'}), 'Mystery Tech Inc')
        html = self.client.get(LIST).content.decode()
        self.assertLess(html.index('Finance and insurance'), html.index(UNCHECKED_INDUSTRY))

    def test_junk_filters_are_ignored(self):
        r = self.client.get(LIST, {'province': "x' OR 1=1", 'view': 'nope', 'sort': 'nope', 'page': 'abc'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Alpha Credit Union')

    def test_it_is_the_first_explore_tab_and_emerging_still_works(self):
        r = self.client.get(reverse('hiring_from_canada'))
        self.assertContains(r, f'href="{LIST}"')
        self.assertNotContains(r, '>Emerging careers<')
        self.assertEqual(self.client.get(reverse('emerging')).status_code, 200)

    def test_in_the_sitemap_and_the_suggest_form_is_not(self):
        sitemap = self.client.get(reverse('sitemap')).content.decode()
        self.assertIn(LIST, sitemap)
        self.assertNotIn('/careers/hiring-across-canada/suggest/', sitemap)
        # The suggest form stays out of search with a noindex tag crawlers can see, rather than a
        # robots.txt block that could still leave a bare address listed (SEO audit, 2026-12-14)
        self.assertNotIn('Disallow: /careers/hiring-across-canada/suggest/',
                         self.client.get('/robots.txt').content.decode())
        self.assertContains(self.client.get('/careers/hiring-across-canada/suggest/'),
                            '<meta name="robots" content="noindex, follow">')

    def test_filtered_and_paginated_views_are_noindex_follow(self):
        # Parameterised directory URLs (?view=, ?page=) must not be indexed;
        # the clean base page stays indexable and is the canonical URL.
        base = self.client.get(LIST)
        self.assertNotContains(base, 'noindex')
        self.assertRegex(base.content.decode(),
                         r'<link rel="canonical" href="[^"]*/careers/hiring-across-canada/">')
        for params in ({'view': 'hiring'}, {'page': '2'}, {'view': 'hiring', 'page': '9'}):
            r = self.client.get(LIST, params)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, '<meta name="robots" content="noindex, follow">')
            self.assertRegex(r.content.decode(),
                             r'<link rel="canonical" href="[^"]*/careers/hiring-across-canada/">')
            self.assertNotIn('view=', self._canonical(r))
            self.assertNotIn('page=', self._canonical(r))

    @staticmethod
    def _canonical(response):
        html = response.content.decode()
        start = html.find('<link rel="canonical"')
        return html[start:html.find('>', start)] if start >= 0 else ''


class SuggestTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_suggestion_waits_for_review(self):
        r = self.client.post(SUGGEST, suggestion())
        self.assertRedirects(r, SUGGEST + '?sent=1')
        s = DirectoryEmployer.objects.get(name='Prairie Books Co')
        self.assertEqual((s.status, s.origin, s.times_suggested), ('pending', 'suggested', 1))
        self.assertEqual(s.suggested_website, 'https://prairiebooks.ca')
        self.assertEqual(s.careers_url, '')  # the visitor's link never goes on the card by itself
        self.assertNotContains(self.client.get(LIST), 'Prairie Books Co')

    def test_same_company_again_is_counted_not_duplicated(self):
        self.client.post(SUGGEST, suggestion())
        self.client.post(SUGGEST, suggestion(name='PRAIRIE BOOKS CO.', note=''))
        self.assertEqual(DirectoryEmployer.objects.get().times_suggested, 2)

    def test_already_listed_company_is_not_queued(self):
        import_list([entry('Prairie Books Co', u='https://prairiebooks.ca/careers')])
        r = self.client.post(SUGGEST, suggestion(name='Prairie Books Company'))
        self.assertRedirects(r, SUGGEST + '?sent=listed')
        self.assertEqual(DirectoryEmployer.objects.filter(origin='suggested').count(), 0)

    def test_hidden_company_without_a_careers_page_can_still_be_suggested(self):
        import_list([entry('Prairie Books Co')])
        r = self.client.post(SUGGEST, suggestion())
        self.assertRedirects(r, SUGGEST + '?sent=1')
        self.assertEqual(DirectoryEmployer.objects.filter(origin='suggested').count(), 1)

    def test_links_and_markup_are_refused_in_text_fields(self):
        for field, value in [('name', 'Visit www.spam.biz now'), ('name', '<b>Acme</b>'),
                             ('city', 'see http://x.ca'), ('note', 'email me at a@b.ca'), ('note', 'go to cheap.com')]:
            r = self.client.post(SUGGEST, suggestion(**{field: value}))
            self.assertEqual(r.status_code, 200, (field, value))
        self.assertFalse(DirectoryEmployer.objects.exists())

    def test_website_must_be_the_company_own_site(self):
        for url in ['https://www.facebook.com/acme', 'https://ca.indeed.com/cmp/acme', 'javascript:alert(1)',
                    'ftp://acme.ca', 'not a url']:
            self.assertEqual(self.client.post(SUGGEST, suggestion(website=url)).status_code, 200, url)
        self.assertFalse(DirectoryEmployer.objects.exists())

    def test_bots_filling_the_hidden_field_are_dropped_quietly(self):
        r = self.client.post(SUGGEST, suggestion(fax='555'))
        self.assertRedirects(r, SUGGEST + '?sent=1')
        self.assertFalse(DirectoryEmployer.objects.exists())

    def test_suggestions_are_limited_per_visitor(self):
        for i in range(5):
            self.client.post(SUGGEST, suggestion(name=f'Company {chr(65 + i)} Books'))
        r = self.client.post(SUGGEST, suggestion(name='One Too Many'))
        self.assertEqual(r.status_code, 429)
        self.assertEqual(DirectoryEmployer.objects.count(), 5)

    def test_form_page_is_public(self):
        r = self.client.get(SUGGEST)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Suggest a company')
        self.assertContains(r, 'csrfmiddlewaretoken')


class ReviewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('boss', 'boss@example.com', 'x')
        self.ma = DirectoryEmployerAdmin(DirectoryEmployer, AdminSite())

    def _request(self):
        from django.contrib.messages.storage.fallback import FallbackStorage
        req = RequestFactory().post('/')
        req.user = self.admin
        req.session = {}
        req._messages = FallbackStorage(req)
        return req

    def test_listing_a_suggestion_needs_a_logged_check(self):
        s = DirectoryEmployer.objects.create(name='Prairie Books Co', origin='suggested', status='pending', provinces=',AB,')
        list_on_page(self.ma, self._request(), DirectoryEmployer.objects.filter(pk=s.pk))
        s.refresh_from_db()
        self.assertEqual(s.status, 'pending')
        s.review_notes = 'Own site prairiebooks.ca with info@ address; Lethbridge Chamber member.'
        s.save()
        list_on_page(self.ma, self._request(), DirectoryEmployer.objects.filter(pk=s.pk))
        s.refresh_from_db()
        self.assertEqual(s.status, 'pending')  # no careers page yet
        s.careers_url = 'https://prairiebooks.ca/careers'
        s.save()
        list_on_page(self.ma, self._request(), DirectoryEmployer.objects.filter(pk=s.pk))
        s.refresh_from_db()
        self.assertEqual(s.status, 'listed')
        self.assertIsNotNone(s.reviewed_at)
        self.assertContains(self.client.get(LIST), 'Prairie Books Co')

    def test_western_financial_is_never_listed(self):
        s = DirectoryEmployer.objects.create(name='Western Financial Group', origin='suggested', status='pending',
                                             review_notes='checked')
        list_on_page(self.ma, self._request(), DirectoryEmployer.objects.filter(pk=s.pk))
        s.refresh_from_db()
        self.assertEqual(s.status, 'pending')

    def test_norm_name(self):
        self.assertEqual(norm_name('ACME Farms Ltd.'), norm_name('Acme Farms'))
        self.assertEqual(norm_name('A & P Fruit Growers Inc'), 'a and p fruit growers')


class AdminPagesTests(TestCase):
    def test_review_queue_opens_for_the_admin(self):
        from django_otp.oath import totp
        from django_otp.plugins.otp_totp.models import TOTPDevice
        cache.clear()
        boss = User.objects.create_superuser('boss', 'boss@x.ca', 'Long-pass-123!')
        device = TOTPDevice.objects.create(user=boss, name='Authenticator app', confirmed=True)
        self.client.post('/admin/login/', {'username': 'boss', 'password': 'Long-pass-123!',
                                           'otp_token': f'{totp(device.bin_key):06d}', 'next': '/admin/'})
        s = DirectoryEmployer.objects.create(name='Prairie Books Co', origin='suggested', status='pending',
                                             provinces=',AB,', suggested_website='https://prairiebooks.ca',
                                             suggestion_note='They hire bookkeepers', times_suggested=2)
        DirectoryEmployer.objects.create(name='Already Listed', origin='list', status='listed')
        r = self.client.get('/admin/directory/companysuggestion/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Prairie Books Co')
        self.assertNotContains(r, 'Already Listed')
        r = self.client.get(f'/admin/directory/companysuggestion/{s.pk}/change/')
        self.assertContains(r, 'They hire bookkeepers')
        self.assertEqual(self.client.get('/admin/directory/directoryemployer/').status_code, 200)

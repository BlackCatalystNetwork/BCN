"""First-party page-view counts (Banks, 2026-12-10): daily totals per page, nothing personal.

The app counts its own visits so Banks can see which pages members open — in particular
the two employer pages, for the merge decision — without any third-party tracker.
"""
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.utils import timezone

from .middleware import PageViewMiddleware, record_page_view, should_count_page_view
from .models import PageViewDaily


def _get_response(request):
    return HttpResponse('ok')


def _request(path='/', method='GET'):
    return RequestFactory().generic(method, path)


class ShouldCountTests(TestCase):
    def test_get_of_a_page_counts(self):
        self.assertTrue(should_count_page_view(_request('/')))
        self.assertTrue(should_count_page_view(_request('/careers/hiring-from-canada/')))

    def test_sensitive_paths_are_not_counted(self):
        for path in ['/results/example-token/', '/network/42/', '/confirm-email/example-token/', '/reset/abc/token/', '/newsletter/unsubscribe/token/', '/feedback/stop/token/', '/talent/intro/token/']:
            self.assertFalse(should_count_page_view(_request(path)), path)
        self.assertTrue(should_count_page_view(_request('/results/')))
        self.assertTrue(should_count_page_view(_request('/network/')))

    def test_post_does_not_count(self):
        self.assertFalse(should_count_page_view(_request('/', 'POST')))

    def test_static_media_and_admin_do_not_count(self):
        for path in ['/static/css/app.css', '/media/resumes/x.pdf', '/admin/', '/admin/core/']:
            self.assertFalse(should_count_page_view(_request(path)), path)

    def test_health_check_and_machine_files_do_not_count(self):
        for path in ['/healthz/', '/favicon.ico', '/robots.txt', '/sitemap.xml', '/llms.txt']:
            self.assertFalse(should_count_page_view(_request(path)), path)


class RecordPageViewTests(TestCase):
    def test_increments_the_same_daily_row(self):
        record_page_view('/')
        record_page_view('/')
        row = PageViewDaily.objects.get(path='/', date=timezone.localdate())
        self.assertEqual(row.count, 2)
        self.assertEqual(PageViewDaily.objects.count(), 1)

    def test_a_database_failure_never_breaks_the_page(self):
        # Counting is best-effort: if the database is down, the page still serves.
        from unittest import mock
        with mock.patch('core.middleware.PageViewDaily') as fake:
            fake.objects.filter.side_effect = Exception('database down')
            record_page_view('/')  # must not raise


class MiddlewareTests(TestCase):
    def test_only_a_served_page_counts(self):
        middleware = PageViewMiddleware(lambda request: HttpResponse('ok'))
        middleware(_request('/'))
        self.assertEqual(PageViewDaily.objects.get(path='/').count, 1)

        not_found = PageViewMiddleware(lambda request: HttpResponse('missing', status=404))
        not_found(_request('/no-such-page/'))
        self.assertFalse(PageViewDaily.objects.filter(path='/no-such-page/').exists())

        redirect = PageViewMiddleware(lambda request: HttpResponse(status=302))
        redirect(_request('/'))
        self.assertEqual(PageViewDaily.objects.get(path='/').count, 1)


class EndToEndTests(TestCase):
    def test_gets_count_and_query_strings_are_stripped(self):
        self.client.get('/')
        self.client.get('/?utm_source=whatsapp')
        self.client.get('/careers/hiring-from-canada/')
        self.client.get('/careers/hiring-across-canada/')
        rows = {r.path: r.count for r in PageViewDaily.objects.all()}
        # The query string is gone: both landing visits land on the same '/' row.
        self.assertEqual(rows, {'/': 2,
                                '/careers/hiring-from-canada/': 1,
                                '/careers/hiring-across-canada/': 1})

    def test_post_does_not_count(self):
        self.client.post('/login/', {'username': 'nobody@x.ca', 'password': 'wrong-password'})
        self.assertFalse(PageViewDaily.objects.filter(path='/login/').exists())


class PrivacyTests(TestCase):
    def test_nothing_personal_can_be_stored(self):
        # The model has no field for an IP, a user, a user agent or a query string —
        # privacy holds by construction, not by a promise in the middleware.
        fields = {f.name for f in PageViewDaily._meta.get_fields()}
        self.assertEqual(fields, {'id', 'path', 'date', 'count'})


class AdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('boss@x.ca', 'boss@x.ca', 'boss-password')
        PageViewDaily.objects.create(path='/careers/hiring-from-canada/', date=timezone.localdate(),
                                     count=3)
        PageViewDaily.objects.create(path='/careers/hiring-across-canada/', date=timezone.localdate(),
                                     count=1)

    def test_changelist_shows_the_30_day_totals(self):
        self.client.force_login(self.admin)
        r = self.client.get('/admin/core/pageviewdaily/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('Page totals, last 30 days', html)
        self.assertIn('/careers/hiring-from-canada/', html)
        self.assertIn('3', html)

    def test_changelist_is_read_only(self):
        self.client.force_login(self.admin)
        r = self.client.get('/admin/core/pageviewdaily/add/')
        self.assertEqual(r.status_code, 403)

    def test_members_cannot_see_the_counts(self):
        member = User.objects.create_user('ada@x.ca', 'ada@x.ca', 'member-password')
        self.client.force_login(member)
        r = self.client.get('/admin/core/pageviewdaily/')
        self.assertEqual(r.status_code, 302)

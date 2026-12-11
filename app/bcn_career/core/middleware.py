from django.db import IntegrityError
from django.db.models import F
from django.utils import timezone
from django.utils.cache import patch_cache_control

from .models import PageViewDaily

# The app never needs the camera, microphone, location, payments or USB,
# so browsers are told to block them on every page.
PERMISSIONS_POLICY = 'camera=(), microphone=(), geolocation=(), payment=(), usb=()'

# Content-Security-Policy (security review, 2026-10-26): browsers run only scripts, styles and fonts
# served by this site. If a bug ever let someone slip a <script> or an onclick into a page, the browser
# would refuse to run it. So: no inline <script>, <style>, style="" or on...="" in templates (put them in
# static/js or static/css; core/test_csp.py checks every template), and no outside scripts or fonts.
CONTENT_SECURITY_POLICY = '; '.join([
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


class PermissionsPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('Permissions-Policy', PERMISSIONS_POLICY)
        response.setdefault('Content-Security-Policy', CONTENT_SECURITY_POLICY)
        return response


class NoStoreForMembersMiddleware:
    """Pages shown to a signed-in member are never kept by the browser, so pressing Back after
    signing out (on a shared or library computer) can't bring a member's page back (break test, 2026-11-28)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated and not response.has_header('Cache-Control'):
            patch_cache_control(response, no_store=True, private=True)
        return response


# First-party page-view counts (Banks, 2026-12-10): the app counts its own visits, one row per
# page per day, so Banks can see which pages members open without any third-party tracker.
# Nothing personal is ever recorded: request.path already drops the query string (which can
# carry a token), and the counter never looks at the IP, the user or the user agent.
PAGE_VIEW_EXCLUDED_PREFIXES = ('/static/', '/media/', '/admin/')
PAGE_VIEW_EXCLUDED_PATHS = {'/healthz/', '/favicon.ico', '/robots.txt', '/sitemap.xml', '/llms.txt'}


def should_count_page_view(request):
    """Only a GET of a real app page counts: no POSTs, no files, no admin, no health check."""
    if request.method != 'GET':
        return False
    path = request.path
    if path in PAGE_VIEW_EXCLUDED_PATHS:
        return False
    return not path.startswith(PAGE_VIEW_EXCLUDED_PREFIXES)


def record_page_view(path):
    """Atomic daily increment. Counting must never break a page, so a database failure is
    swallowed: the worst case is a missing count, never a 500 for a member."""
    today = timezone.localdate()
    try:
        updated = PageViewDaily.objects.filter(path=path, date=today).update(count=F('count') + 1)
        if not updated:
            try:
                PageViewDaily.objects.create(path=path, date=today, count=1)
            except IntegrityError:
                # Another request created the row first; the increment above missed it.
                PageViewDaily.objects.filter(path=path, date=today).update(count=F('count') + 1)
    except Exception:
        pass


class PageViewMiddleware:
    """Counts a page visit once the page was actually served (status 200 only, so redirects
    and missing pages don't count as visits)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 200 and should_count_page_view(request):
            record_page_view(request.path)
        return response

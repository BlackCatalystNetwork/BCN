from urllib.parse import urlsplit

from django.db import IntegrityError
from django.db.models import F
from django.utils import timezone
from django.utils.cache import patch_cache_control

from .models import PageViewDaily, ToolUseDaily, VisitSourceDaily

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


# Kinds of source for VisitSourceDaily (SEO sprint, Banks 2026-12-14). Matched on the referring site's
# host name only; the address itself is never stored.
SEARCH_HOSTS = ('google.', 'bing.com', 'duckduckgo.com', 'search.yahoo.', 'yahoo.com', 'ecosia.org',
                'search.brave.com', 'yandex.', 'baidu.com', 'qwant.com', 'startpage.com')
SOCIAL_HOSTS = ('facebook.com', 'fb.com', 'instagram.com', 'linkedin.com', 'lnkd.in', 't.co', 'x.com',
                'twitter.com', 'whatsapp.com', 'wa.me', 'youtube.com', 'tiktok.com', 'reddit.com', 'threads.net')
AI_HOSTS = ('chatgpt.com', 'chat.openai.com', 'perplexity.ai', 'claude.ai', 'gemini.google.com',
            'copilot.microsoft.com')
BCN_WEBSITE_HOSTS = ('blackcatalystnetwork.ca', 'www.blackcatalystnetwork.ca')


def _host_matches(host, patterns):
    return any(host == p or host.endswith('.' + p) or (p.endswith('.') and (host.startswith(p) or f'.{p}' in host))
               for p in patterns)


def visit_source(referer, own_host):
    """The kind of site a visitor came from, or None for no referrer or a page of this app."""
    host = (urlsplit(referer or '').hostname or '').lower()
    if not host or host == (own_host or '').lower().split(':')[0]:
        return None
    if host in BCN_WEBSITE_HOSTS:
        return 'bcn_website'
    if _host_matches(host, AI_HOSTS):  # before search: gemini.google.com is not Google search
        return 'ai'
    if _host_matches(host, SEARCH_HOSTS):
        return 'search'
    if _host_matches(host, SOCIAL_HOSTS):
        return 'social'
    return 'other'


def record_visit_source(path, source):
    """Same atomic daily increment as record_page_view; never breaks a page."""
    today = timezone.localdate()
    rows = VisitSourceDaily.objects.filter(path=path, date=today, source=source)
    try:
        if not rows.update(count=F('count') + 1):
            try:
                VisitSourceDaily.objects.create(path=path, date=today, source=source, count=1)
            except IntegrityError:
                rows.update(count=F('count') + 1)
    except Exception:
        pass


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


def record_tool_use(event, detail=''):
    """Count one use of a free tool (a finished resume check, a template download), totals only.
    Same atomic daily increment as record_page_view; never breaks the tool."""
    today = timezone.localdate()
    rows = ToolUseDaily.objects.filter(event=event, detail=detail, date=today)
    try:
        if not rows.update(count=F('count') + 1):
            try:
                ToolUseDaily.objects.create(event=event, detail=detail, date=today, count=1)
            except IntegrityError:
                rows.update(count=F('count') + 1)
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
            try:
                source = visit_source(request.META.get('HTTP_REFERER'), request.get_host())
            except Exception:  # a bad Host header must never break a page
                source = None
            if source:
                record_visit_source(request.path, source)
        return response

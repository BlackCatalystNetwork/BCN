from django.conf import settings

from .faq import organization_schema

DEFAULT_DESCRIPTION = ('Free career tool from Black Catalyst Network. Upload your resume or list your skills to see the Canadian '
                       'roles you fit, your skill gaps and next steps. Built for Black professionals and skilled '
                       'newcomers in Canada.')


# Pages on the main website (BlackCatalystNetwork/BCN-website: src/site.config.ts), shown in the app footer.
# For employers is off the website until the business plan is final (Banks, 2026-12-05); put
# ('/employers/', 'For employers') back first in this list when it returns.
WEBSITE_PAGES = [
    ('/resources/', 'For job seekers'),
    ('/webinars/', 'Webinars'),
    ('/resources/#guides', 'Guides'),
    ('/our-story/', 'Our story'),
    ('/contact/', 'Contact'),
]


# The header's "Explore careers" link stays highlighted on its tabs (core.views.EXPLORE_TABS).
EXPLORE_PAGES = ['employer_directory', 'directory_suggest', 'emerging', 'hiring_from_canada', 'resume_template']


def website_links():
    base = settings.WEBSITE_URL.rstrip('/')
    if not settings.NEW_WEBSITE_LIVE:
        return [(base + '/', 'blackcatalystnetwork.ca')]
    return [(base + path, label) for path, label in WEBSITE_PAGES]


def member_ready(request):
    """Member-only links show once the email is confirmed; before that they would only bounce back."""
    from .email_confirm import is_confirmed
    user = getattr(request, 'user', None)
    if not (user and user.is_authenticated):
        return False
    return is_confirmed(user) or not settings.EMAIL_CONFIRMATION_REQUIRED


def site_meta(request):
    """Canonical and Open Graph URLs come from SITE_URL, never the request's Host header."""
    return {
        'site_url': settings.SITE_URL.rstrip('/'),
        'default_description': DEFAULT_DESCRIPTION,
        'default_og_title': 'BCN career app | Black Catalyst Network',
        'website_links': website_links(),
        'website_url': settings.WEBSITE_URL.rstrip('/'),
        'explore_pages': EXPLORE_PAGES,
        'organization_schema': organization_schema(settings.SITE_URL),
        'story_form_url': settings.STORY_FORM_URL,
        'google_review_url': settings.GOOGLE_REVIEW_URL,
        'support_url': settings.SUPPORT_URL,
        'member_ready': member_ready(request),
    }

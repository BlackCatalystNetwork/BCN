import json
import logging
import os
import random
import re
import secrets
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404, HttpResponse, HttpResponsePermanentRedirect, JsonResponse
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from django.db import IntegrityError, transaction
from urllib.parse import urlencode
from django.contrib import messages

from .models import (
    Profile, JobTitle, SkillProfile, GapReport,
    ShareToken, MemberConnection, SECTOR_CHOICES, SECTOR_STATUS,
    NEWSLETTER_CONSENT_TEXT, MAX_YEARS_EXPERIENCE,
)
from .matching import MATCHER_VERSION
from .reports import match_skill_profile
from .jobbank import search_jobs as jb_search, verified_only
from .faq import FREE_TOOLS, free_tool_schema
from .resume_check import check_resume
from .titles import title_urls
from .skills_by_role import role_urls
from .work_while_you_qualify import qualify_urls
from .resume_parser import extract_skills, read_resume, skills_from_text, sniff_type
from . import throttle
from .accounts import delete_member
from . import newsletter
from . import email_confirm
from .signup_guard import MAX_EMAIL_LENGTH, MAX_NAME_LENGTH, email_problem, name_problem  # names, cities, countries and typed skills
from .first_jobs import first_job_cards, is_new_to_work

security_log = logging.getLogger('bcn.security')


SECTOR_NAMES = {k: v for k, v in SECTOR_CHOICES}
# Only plain web links on member profiles: a "javascript:" link would run in other members' browsers
SAFE_URL_RE = re.compile(r'^https?://[^\s<>"\']+$', re.IGNORECASE)
SECTOR_MAP = dict(SECTOR_CHOICES)


# Shown as "Last updated" on both legal pages. Change it whenever either page changes.
LEGAL_UPDATED = 'October 22, 2026'  # terms of use
PRIVACY_UPDATED = 'December 14, 2026'  # visit counts and where visits come from, as totals only
# The journey screen's own wording, so the profile shows the answer as the member saw it
JOURNEY_LABELS = {'pre_arrival': 'Not in Canada yet', 'just_arrived': 'In Canada under 6 months',
                  'been_here': 'In Canada 6 months or more'}


# One "Explore careers" link in the header opens these pages, which share tabs (Banks, 2026-10-23)
# Banks, 2026-11-17: Hiring across Canada (the employer directory, directory app) replaced the Emerging tab;
# /careers/emerging/ still works for links already shared.
EXPLORE_TABS = [('employer_directory', 'Hiring across Canada', 'Across Canada'),
                ('hiring_from_canada', 'International employers', 'International'),
                ('resume_template', 'Free resume template', 'Resume template')]


def hiring_from_canada_view(request):
    """International employers that hire people based in Canada, grouped by how they hire. Public, so it can be shared."""
    from .employers import BOARDS, CHECKED, EMPLOYERS, FIELDS, MODELS
    from .faq import breadcrumb_schema
    models = [{'label': label, 'blurb': blurb, 'employers': [
        {'name': n, 'nonprofit': np, 'fields': f, 'url': u, 'catch': c}
        for n, m, np, f, u, c in EMPLOYERS if m == key]} for key, label, blurb in MODELS]
    return render(request, 'screens/hiring_from_canada.html', {
        'models': models, 'boards': BOARDS, 'fields': FIELDS, 'checked': CHECKED, 'explore_tabs': EXPLORE_TABS,
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('International employers', request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'International employers that hire people based in Canada, from Black Catalyst Network:',
    })


def emerging_view(request):
    """Emerging careers: newer and growing roles from published lists. Public, so it can be shared."""
    from .emerging import CAREER_US_TITLES, EMERGING, GROUPS, SHRINKING, SOURCES, STARTING_POINT
    from .role_summaries import info_for
    from .skills_by_role import NOT_PUBLIC, role_slug
    from .us_titles import us_titles_for
    titles = dict(JobTitle.objects.values_list('id', 'title'))
    careers = [{
        'name': name, 'what': what, 'suits': suits, 'note': note,
        'sources': [SOURCES[s] for s in srcs],
        'role': titles.get(role_id), 'starting_point': name in STARTING_POINT,
        'skills_slug': role_slug(role_id) if role_id in titles and role_id not in NOT_PUBLIC else '',
        'us_titles': CAREER_US_TITLES.get(name) or us_titles_for(role_id),
    } for name, what, srcs, suits, role_id, note in EMERGING]
    by_name = {c['name']: c for c in careers}
    groups = [{'name': g, 'careers': [by_name[n] for n in names]} for g, names in GROUPS]
    shrinking = [{'name': name, 'moves': [{'title': titles[r],
                                            'slug': role_slug(r) if r not in NOT_PUBLIC else ''}
                                           for r in moves if r in titles]} for name, moves in SHRINKING]
    from .faq import breadcrumb_schema
    return render(request, 'screens/emerging.html', {
        'groups': groups, 'shrinking': shrinking, 'sources': list(SOURCES.values()),
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Emerging careers', request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'Emerging careers worth exploring, from Black Catalyst Network:',
        'explore_tabs': EXPLORE_TABS,
    })


# Free resume template page (Banks, 2026-10-23). Public, no account. Replace files at the same names to update.
RESUME_DOWNLOADS = [
    {'name': 'Resume template', 'note': 'For most people', 'kind': 'Word',
     'slug': 'resume-template', 'file': 'downloads/BCN-Free-ATS-Resume-Template.docx'},
    {'name': 'Resume template: entry level or career changer', 'note': 'Education and projects first',
     'kind': 'Word', 'slug': 'resume-template-entry-level', 'file': 'downloads/BCN-Free-ATS-Resume-Template-Entry-Level.docx'},
    {'name': 'Resume template: senior or executive', 'note': 'For leadership roles', 'kind': 'Word',
     'slug': 'resume-template-senior', 'file': 'downloads/BCN-Free-ATS-Resume-Template-Senior.docx'},
    {'name': 'How-to guide', 'note': 'Tailoring, keywords and the plain-text test', 'kind': 'PDF',
     'slug': 'resume-guide', 'file': 'downloads/BCN-Free-ATS-Resume-Guide.pdf'},
    {'name': 'Plain-text version', 'note': 'For job portals that ask for plain text', 'kind': 'TXT',
     'slug': 'resume-template-plain-text', 'file': 'downloads/BCN-Free-ATS-Resume-Template-Plain-Text.txt'},
    {'name': 'Job tracker', 'note': 'Track applications, follow-ups and interviews', 'kind': 'Excel',
     'slug': 'job-tracker', 'file': 'downloads/BCN-job-tracker-template.xlsx'},
]


def resume_template_download_view(request, slug):
    """Count the download (totals only, SEO remediation Banks 2026-12-14), then send the file.
    The files themselves stay in static/downloads at the same names; replace them there to update."""
    from .middleware import record_tool_use
    download = next((d for d in RESUME_DOWNLOADS if d['slug'] == slug), None)
    if download is None:
        raise Http404
    record_tool_use('template_download', slug)
    return redirect(static(download['file']))


def resume_template_view(request):
    from .faq import breadcrumb_schema
    return render(request, 'screens/resume_template.html', {
        'downloads': RESUME_DOWNLOADS,
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Free resume template', request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'A free resume template that hiring software can read, from Black Catalyst Network:',
        'explore_tabs': EXPLORE_TABS,
    })


# Public pages search engines may list. Everything personal stays out of robots.txt's allow list.
# Sign-up and sign-in pages stay out (AEO/SEO handover, 2026-10-24)
SITEMAP_PAGES = ['landing', 'before_you_arrive', 'employer_directory', 'emerging', 'hiring_from_canada', 'resume_template', 'resume_check',
                 'job_titles', 'skills_by_role', 'work_while_you_qualify', 'privacy', 'terms']
# /forgot-password/ and the suggest page are not disallowed here: they carry a noindex meta tag instead,
# which crawlers can only honour if they may fetch the page (SEO audit, 2026-12-14). /reset/ stays
# disallowed because its addresses carry a token.
ROBOTS_DISALLOW = ['/admin/', '/talent/', '/api/', '/profile/', '/results/', '/network/', '/resume/',
                   '/skills/', '/journey/', '/sector/', '/cta/', '/reset/', '/newsletter/']


def robots_txt(request):
    lines = ['User-agent: *'] + [f'Disallow: {p}' for p in ROBOTS_DISALLOW]
    lines += ['', f"Sitemap: {settings.SITE_URL.rstrip('/')}{reverse('sitemap')}", '']
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')


# When each sitemap page's content last really changed, for its lastmod date (SEO audit, 2026-12-14).
# These used to come from file modification times, but the deploy copies the code with git archive, which
# stamps every file with the merge date: every deploy made all 373 pages look changed that day, and search
# engines learn to ignore dates like that. So the dates live here instead. When you change a page's
# content (its template or the data behind it), move its date to that day in the same change.
SITEMAP_LASTMOD = {
    'landing': '2026-12-14',
    'before_you_arrive': '2026-12-14',
    'employer_directory': '2026-12-14',
    'emerging': '2026-12-14',
    'hiring_from_canada': '2026-12-12',
    'resume_template': '2026-12-14',
    'resume_check': '2026-12-10',
    'job_titles': '2026-12-14',
    'skills_by_role': '2026-12-14',
    'work_while_you_qualify': '2026-12-14',
    'privacy': '2026-12-14',
    'terms': '2026-12-14',
}
# The generated page families share one date each: the newest change to their template or data files
TITLE_PAGES_LASTMOD = '2026-12-14'
ROLE_PAGES_LASTMOD = '2026-12-14'
QUALIFY_PAGES_LASTMOD = '2026-12-14'


def sitemap_xml(request):
    base = settings.SITE_URL.rstrip('/')
    urls = [{'loc': base + reverse(name), 'lastmod': SITEMAP_LASTMOD[name]} for name in SITEMAP_PAGES]
    urls += [{'loc': base + path, 'lastmod': TITLE_PAGES_LASTMOD} for path in title_urls()]
    urls += [{'loc': base + path, 'lastmod': ROLE_PAGES_LASTMOD} for path in role_urls()]
    urls += [{'loc': base + path, 'lastmod': QUALIFY_PAGES_LASTMOD} for path in qualify_urls()]
    return render(request, 'sitemap.xml', {'urls': urls}, content_type='application/xml; charset=utf-8')


def llms_txt(request):
    """A plain summary of the app's free public pages for AI tools (same idea as the website's llms.txt)."""
    from .before_you_arrive import PRE_ARRIVAL_FAQ
    return render(request, 'llms.txt', {'base': settings.SITE_URL.rstrip('/'), 'tools': FREE_TOOLS,
                                        'faq': PRE_ARRIVAL_FAQ},
                  content_type='text/plain; charset=utf-8')


def favicon(request):
    return HttpResponsePermanentRedirect(static('favicon.ico'))


def privacy_view(request):
    """Privacy policy. Public: people read it before they sign up."""
    return render(request, 'screens/privacy.html', {'updated': PRIVACY_UPDATED})


def terms_view(request):
    """Terms of use. Public: people read it before they sign up."""
    return render(request, 'screens/terms.html', {'updated': LEGAL_UPDATED})


HOW_IT_WORKS = [
    ('Share your experience', 'Upload a resume, or answer a few quick questions.'),
    ('See your matches', 'Canadian job titles that fit, with what each one needs.'),
    ('Take your next step', 'Your skill gaps and what to do next for each role.'),
]


# Free tools linked on the homepage (SEO sprint, Banks 2026-12-14): the pre-arrival page first
LANDING_TOOL_LINKS = [('before_you_arrive', 'Moving to Canada? Start here'),
                      ('job_titles', "What's my job called in Canada?"),
                      ('resume_check', 'Free Canadian resume check'),
                      ('skills_by_role', 'Skills needed for Canadian jobs'),
                      ('work_while_you_qualify', 'Jobs while you get licensed'),
                      ('emerging', 'Emerging careers in Canada')]  # resume template stays off the homepage body (Banks)


def landing(request):
    """Screen 0: Value Preview — shows sample results before account."""
    from .landing_samples import SAMPLES
    from .faq import LANDING_FAQ, faq_schema
    return render(request, 'screens/landing.html', {'sample': random.choice(SAMPLES), 'how_it_works': HOW_IT_WORKS,
                                                    'faq': LANDING_FAQ, 'faq_schema': faq_schema(),
                                                    'free_tool_links': LANDING_TOOL_LINKS,
                                                    'app_schema': free_tool_schema(settings.SITE_URL, '/', *FREE_TOOLS['app'])})


SIGNUPS_PER_IP_PER_HOUR = 20  # room for a sign-up session at a community event
SIGNUP_EXISTS_CHECKS_PER_HOUR = 10


def register_view(request):
    """Screen 1: Create Account."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        city = request.POST.get('city', '').strip()
        country = request.POST.get('country', '').strip()
        password = request.POST.get('password', '')
        consent = request.POST.get('consent')

        errors = {}
        if not name:
            errors['name'] = 'Type your name.'
        elif name_problem(name):
            errors['name'] = name_problem(name)
        if email_problem(email):
            errors['email'] = email_problem(email)
        if not city:
            errors['city'] = 'Type your city.'
        elif len(city) > MAX_NAME_LENGTH:
            errors['city'] = f'Use {MAX_NAME_LENGTH} characters or fewer.'
        if not country:
            errors['country'] = 'Type your country.'
        elif len(country) > MAX_NAME_LENGTH:
            errors['country'] = f'Use {MAX_NAME_LENGTH} characters or fewer.'
        try:
            validate_password(password, user=User(username=email, email=email,
                                                  first_name=name.split()[0] if name else ''))
        except ValidationError as e:
            errors['password'] = ' '.join(e.messages)
        if not consent:
            errors['consent'] = 'Tick this box to agree to the privacy policy and terms of use.'
        if not request.POST.get('age_confirm'):
            errors['age_confirm'] = 'Tick this box to confirm you are 18 or older.'

        ip = throttle.client_ip(request)
        email_exists = False
        if not errors and User.objects.filter(username__iexact=email).exists():
            # Counted, so nobody can test thousands of addresses to see who is a member.
            # Sign-up never signs anyone in, even with the right password: passwords are only
            # checked on the sign-in page, behind its wrong-guess limits (break test, 2026-11-28).
            if throttle.hit('signup-exists-ip', ip, 60 * 60) > SIGNUP_EXISTS_CHECKS_PER_HOUR:
                errors['email'] = 'Too many tries from this network. Please try again in an hour.'
            else:
                errors['email'] = 'An account with this email already exists. Please sign in.'
                email_exists = True

        if not errors and throttle.is_limited('signup-ip', ip, SIGNUPS_PER_IP_PER_HOUR):
            errors['email'] = 'Too many new accounts from this network. Please try again in an hour.'

        if errors:
            # A password that passed is kept, so a missing city doesn't mean typing it again
            return render(request, 'screens/register.html', {
                'errors': errors, 'form': request.POST, 'existing_email': email if email_exists else '',
                'password': '' if 'password' in errors else password})

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=name.split()[0] if name else '',
                    last_name=' '.join(name.split()[1:]) if len(name.split()) > 1 else '',
                )
                Profile.objects.create(user=user, city=city, country=country)
        except IntegrityError:
            # Two taps that reached the server together: the first made the account, so this
            # one sends the person to sign in instead of an error page (break test, 2026-11-28)
            return redirect(f"{reverse('login')}?{urlencode({'email': email})}")
        throttle.hit('signup-ip', ip, 60 * 60)
        login(request, user)
        send_link(request, user)
        return redirect('email_confirm_pending')

    return render(request, 'screens/register.html')


def send_link(request, user):
    """Email a confirmation link and remember for "Check your email" whether it went,
    so that page never says "We sent a link" when the email service failed."""
    request.session['confirm_link'] = email_confirm.send_confirmation(user)


def sign_in_and_continue(request, user):
    """Sign a member in and send them on: to "Check your email" until they confirm, else where they left off."""
    login(request, user)
    if not email_confirm.is_confirmed(user):
        # Members who joined before confirmation existed, or whose first link went astray, get one now
        send_link(request, user)
        return redirect('email_confirm_pending')
    return redirect(safe_next(request) or next_step(user))


def next_step(user):
    """Where a signed-in member picks up: their results once they have some, else the first step they haven't answered."""
    profile = getattr(user, 'profile', None)
    if profile is None and user.is_staff:
        # Staff accounts (the admin) have no member profile; they belong in the admin
        return 'admin:index'
    if GapReport.objects.filter(user=user).exists():
        return 'results'
    if profile and not profile.journey_stage:
        return 'journey'
    if profile and not profile.target_sectors:
        return 'sector'
    return 'resume'


def member_required(view):
    """login_required for member pages, which all read request.user.profile. A staff account with
    no profile goes to the admin instead of crashing; a member whose profile row is missing gets a
    blank one, as sign-up would have made."""
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.user.is_authenticated and getattr(request.user, 'profile', None) is None:
            if request.user.is_staff:
                return redirect('admin:index')
            Profile.objects.get_or_create(user=request.user)
            request.user.refresh_from_db()
        return view(request, *args, **kwargs)
    return login_required(wrapped)


def safe_next(request):
    """The ?next= page a member was sent to sign in from, if it's on this site."""
    url = request.POST.get('next') or request.GET.get('next') or ''
    if url and url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()},
                                                require_https=request.is_secure()):
        return url
    return ''


# Wrong passwords: 5 for one email from one network, 50 for one email from anywhere, 20 from one
# network. Someone who knows a member's email can't lock them out everywhere from one place.
LOGIN_MAX_FAILURES = 5
LOGIN_MAX_EMAIL_FAILURES = 50
LOGIN_MAX_IP_FAILURES = 20
LOGIN_LOCKOUT_SECONDS = 15 * 60


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        ip = throttle.client_ip(request)
        if len(email) > MAX_EMAIL_LENGTH:
            # No real address is this long, and a very long one makes the database refuse the search
            return render(request, 'screens/login.html', {'error': 'Invalid email or password',
                                                          'next': safe_next(request)})
        pair = f'{email}|{ip}'
        if (throttle.is_limited('login-pair', pair, LOGIN_MAX_FAILURES)
                or throttle.is_limited('login-email', email, LOGIN_MAX_EMAIL_FAILURES)
                or throttle.is_limited('login-ip', ip, LOGIN_MAX_IP_FAILURES)):
            return render(request, 'screens/login.html', {
                'error': 'Too many attempts. Please wait 15 minutes and try again.'}, status=429)
        user = authenticate(request, username=email, password=password)
        if user:
            # An admin signed in here can use the app, but /admin/ still asks for their 6-digit code
            throttle.reset('login-pair', pair)
            return sign_in_and_continue(request, user)
        counts = (throttle.hit('login-pair', pair, LOGIN_LOCKOUT_SECONDS),
                  throttle.hit('login-email', email, LOGIN_LOCKOUT_SECONDS),
                  throttle.hit('login-ip', ip, LOGIN_LOCKOUT_SECONDS))
        if (counts[0] == LOGIN_MAX_FAILURES or counts[1] == LOGIN_MAX_EMAIL_FAILURES
                or counts[2] == LOGIN_MAX_IP_FAILURES):
            security_log.warning('Member login locked: email=%r ip=%s', email, ip)
        return render(request, 'screens/login.html', {'error': 'Invalid email or password', 'email': email,
                                                      'next': safe_next(request)})
    # "Already exists, please sign in" on sign-up links here with the email filled in
    email = request.GET.get('email', '').strip().lower()
    return render(request, 'screens/login.html', {
        'next': safe_next(request), 'email': '' if email_problem(email) else email})


def directory_profiles():
    """Members shown in the directory: opted in, and their email is confirmed."""
    qs = Profile.objects.filter(show_in_directory=True)
    if settings.EMAIL_CONFIRMATION_REQUIRED:
        qs = qs.filter(email_confirmed_at__isnull=False)
    return qs


def email_confirm_pending_view(request):
    """"Check your email": where unconfirmed members land until they click their link."""
    if not request.user.is_authenticated:
        return redirect('login')
    if email_confirm.is_confirmed(request.user):
        return redirect(next_step(request.user))
    return render(request, 'screens/email_confirm_pending.html', {
        'email': request.user.email, 'send_failed': request.session.get('confirm_link') == 'failed'})


def email_confirm_resend_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method != 'POST':  # a bookmarked or typed address
        return redirect('email_confirm_pending')
    send_link(request, request.user)
    result = request.session['confirm_link']
    if result == 'sent':
        messages.success(request, f"We've sent a new link to {request.user.email}.")
    elif result == 'limited':
        messages.info(request, "We've sent a few links this hour. Please check your inbox and spam folder, or try again later.")
    else:
        messages.info(request, "Sorry, we couldn't send the email just now. Please try again in a few minutes.")
    return redirect('email_confirm_pending')


def email_confirm_view(request, token):
    """The link in the confirmation email. It doesn't sign anyone in."""
    user = email_confirm.user_for_token(token)
    if not user or not hasattr(user, 'profile'):
        return render(request, 'screens/email_confirmed.html', {'ok': False}, status=400)
    email_confirm.confirm(user)
    signed_in = request.user.is_authenticated and request.user.pk == user.pk
    return render(request, 'screens/email_confirmed.html', {
        'ok': True, 'signed_in': signed_in, 'other_member': request.user.is_authenticated and not signed_in,
        'next_step': next_step(user) if signed_in else ''})


def logout_view(request):
    """Sign out is a button (POST), so another website can't sign a member out by loading
    this address. A typed or bookmarked /logout/ shows the button instead (break test, 2026-11-28)."""
    if request.method == 'POST':
        logout(request)
        return redirect('landing')
    if not request.user.is_authenticated:
        return redirect('landing')
    return render(request, 'screens/logout.html')


@member_required
def journey_view(request):
    """Screen 2: Journey Stage."""
    if request.method == 'POST':
        stage = request.POST.get('journey_stage')
        if stage in ['pre_arrival', 'just_arrived', 'been_here']:
            profile = request.user.profile
            profile.journey_stage = stage
            profile.save()
            return redirect('profile' if request.GET.get('from') == 'profile' else 'sector')
        return render(request, 'screens/journey.html', {'error': 'Choose one to continue.'})
    return render(request, 'screens/journey.html', {'stage': getattr(getattr(request.user, 'profile', None), 'journey_stage', '')})


@member_required
def sector_view(request):
    """Screen 3: Target Sector."""
    sectors = [
        {
            'id': k,
            'name': v,
            'status': SECTOR_STATUS.get(k, 'coming_soon'),
        }
        for k, v in SECTOR_CHOICES
    ]
    has_coming_soon = any(s['status'] == 'coming_soon' for s in sectors)

    if request.method == 'POST':
        selected = request.POST.getlist('sectors')
        valid = [s for s in selected if s in dict(SECTOR_CHOICES) and SECTOR_STATUS.get(s) != 'coming_soon']
        if valid:
            profile = request.user.profile
            profile.target_sectors = valid
            profile.save()
            return redirect('profile' if request.GET.get('from') == 'profile' else 'resume')
        return render(request, 'screens/sector.html', {
            'sectors': sectors, 'has_coming_soon': has_coming_soon,
            'error': 'Choose at least one sector to continue.'})

    return render(request, 'screens/sector.html', {'sectors': sectors, 'has_coming_soon': has_coming_soon,
                                                   'chosen': getattr(getattr(request.user, 'profile', None), 'target_sectors', None) or []})


UPLOADS_PER_HOUR = 10


def _resume_error(request, error, status=200, **extra):
    """Re-show the resume screen with what the member typed, so an error never wipes their answers."""
    context = {'error': error, 'values': request.POST, 'uploads_left': resume_uploads_left(request.user)}
    context.update(extra)
    return render(request, 'screens/resume.html', context, status=status)


def clean_skill_list(raw):
    """Comma-separated skills, trimmed, capped in length and number, duplicates dropped."""
    skills, seen = [], set()
    for s in raw.split(','):
        s = ' '.join(s.split())[:MAX_NAME_LENGTH]
        if s and s.lower() not in seen:
            seen.add(s.lower())
            skills.append(s)
    return skills[:MAX_TYPED_SKILLS]


MAX_TYPED_SKILLS = 40


@member_required
def resume_view(request):
    """Screen 4: Resume Upload or Manual Entry."""
    if request.method == 'POST':
        mode = request.POST.get('mode')
        request.session.pop('resume_check', None)  # findings belong to the resume they came from

        if mode == 'upload':
            file = request.FILES.get('resume')
            if not file:
                return _resume_error(request, 'Choose a file to upload.')
            if file.size > 5 * 1024 * 1024:
                return _resume_error(request, 'This file is bigger than 5 MB. Upload a smaller PDF or .docx.')
            if resume_uploads_left(request.user) <= 0:
                return _resume_error(request, (
                    "You've used both of your resume uploads. Answer a few questions instead, or email "
                    "info@blackcatalystnetwork.ca if you need to upload a new resume."), status=403)
            if throttle.hit('upload', request.user.pk, 60 * 60) > UPLOADS_PER_HOUR:
                return _resume_error(request, 'You have uploaded a lot of files this hour. Please try again later.',
                                     status=429)
            # Check the file's real type from its contents; the browser's label can't be trusted
            kind = sniff_type(file)
            if kind == 'doc':
                return _resume_error(request, (
                    "This is an older Word file (.doc), which we can't read. In Word or Google Docs, "
                    "choose Save As or Download and pick .docx or PDF, then upload that. "
                    "Or answer a few questions instead."))
            if kind not in ('pdf', 'docx'):
                return _resume_error(request, (
                    "This file isn't a PDF or Word (.docx) document, so we can't read it. "
                    "Please upload a PDF or .docx, or answer a few questions instead."))

            read = read_resume(file, kind)
            skills, parsed_ok, warning = extract_skills(file, kind, text=read.text)
            # The skills step already warns about a resume it can barely read, so that check is left out here
            findings = (check_resume(read.text, read.pages, read.has_picture, check_readability=False,
                                     layout=read.layout) if read.text.strip() else [])
            if findings:
                request.session['resume_check'] = findings
            if not skills:
                # Nothing read: keep no file and don't use up an upload; the member types their skills instead
                sp = SkillProfile.objects.create(
                    user=request.user, source='manual_entry', extracted_skills=[],
                    highest_credential=request.POST.get('highest_credential', '').strip()[:MAX_NAME_LENGTH],
                    current_title=request.POST.get('current_title', '').strip()[:MAX_NAME_LENGTH],
                    target_title=request.POST.get('target_title', '').strip()[:MAX_NAME_LENGTH],
                )
                request.session['skill_profile_id'] = str(sp.id)
                return render(request, 'screens/skills.html', {
                    'skills': [], 'resume_warning': warning + " This didn't use up one of your uploads.",
                    'resume_check': findings,
                })
            sp = SkillProfile.objects.create(
                user=request.user,
                source='resume_upload',
                resume_file=file,
                extracted_skills=skills,
                # Asked on the upload path too, so uploaders get title translation and cert checks
                highest_credential=request.POST.get('highest_credential', '').strip()[:MAX_NAME_LENGTH],
                current_title=request.POST.get('current_title', '').strip()[:MAX_NAME_LENGTH],
                target_title=request.POST.get('target_title', '').strip()[:MAX_NAME_LENGTH],
            )
            request.session['skill_profile_id'] = str(sp.id)
            if warning:
                # Skip straight to manual review with the honest warning
                return render(request, 'screens/skills.html', {
                    'skills': sp.extracted_skills,
                    'resume_warning': warning,
                    'source_label': 'Resume upload (beta)',
                    'resume_check': findings,
                })
            return redirect('skills')

        elif mode == 'manual':
            skills = clean_skill_list(request.POST.get('top_skills', ''))
            years = request.POST.get('years_experience', '').strip()
            if request.POST.get('no_experience') == 'on':
                years = '0'
            # Volunteering, school projects and the like: pick out skills we recognise
            other = request.POST.get('other_experience', '')[:2000]
            seen = {s.lower() for s in skills}
            for s in skills_from_text(other) if other.strip() else []:
                if s.lower() not in seen:
                    seen.add(s.lower())
                    skills.append(s)
            if years and not (re.fullmatch(r'[0-9]{1,2}', years) and int(years) <= MAX_YEARS_EXPERIENCE):
                return render(request, 'screens/resume.html', {
                    'error': f'Years of experience must be a whole number from 0 to {MAX_YEARS_EXPERIENCE}.',
                    'show_manual': True,
                    'values': request.POST,
                })
            sp = SkillProfile.objects.create(
                user=request.user,
                source='manual_entry',
                extracted_skills=skills,
                years_experience=int(years) if years else None,
                highest_credential=request.POST.get('highest_credential', '').strip()[:MAX_NAME_LENGTH],
                current_title=request.POST.get('current_title', '').strip()[:MAX_NAME_LENGTH],
                target_title=request.POST.get('target_title', '').strip()[:MAX_NAME_LENGTH],
            )
            if not skills:
                request.session['skill_profile_id'] = str(sp.id)
                return render(request, 'screens/skills.html', {
                    'skills': sp.extracted_skills,
                    'resume_warning': 'Add at least one skill so we can run a match.',
                })
            request.session['skill_profile_id'] = str(sp.id)
            return redirect('skills')

    return render(request, 'screens/resume.html', {'uploads_left': resume_uploads_left(request.user)})


RESUME_CHECKS_PER_HOUR = 20
# Anyone can check a resume without an account (Banks, 2026-11-21: free tools plan), so visitors
# without one get their own, lower limit per address.
VISITOR_CHECKS_PER_HOUR = 10
VISITOR_CHECKS_PER_DAY = 30
MAX_RESUME_BYTES = 5 * 1024 * 1024


def _resume_check_limited(request):
    """Counts this check and says whether it goes over the limit."""
    if request.user.is_authenticated:
        return throttle.hit('resume-check', request.user.pk, 60 * 60) > RESUME_CHECKS_PER_HOUR
    ip = throttle.client_ip(request)
    over_hour = throttle.hit('resume-check-visitor-hour', ip, 60 * 60) > VISITOR_CHECKS_PER_HOUR
    over_day = throttle.hit('resume-check-visitor-day', ip, 24 * 60 * 60) > VISITOR_CHECKS_PER_DAY
    return over_hour or over_day


def resume_check_view(request):
    """Check my resume: plain-language feedback on common problems (Banks, 2026-11-03).
    Public since 2026-11-21, no account needed, so it can be found in search and shared.
    The file is read once and thrown away. It's never saved and never uses up a resume upload,
    so anyone can fix their resume and check it again as often as they like."""
    context = {
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'A free resume check for job seekers in Canada, from Black Catalyst Network:',
        'tool_schema': free_tool_schema(settings.SITE_URL, request.path, *FREE_TOOLS['resume_check']),
    }
    from .faq import breadcrumb_schema
    context['breadcrumb_schema'] = breadcrumb_schema(settings.SITE_URL, [
        ('BCN career app', '/'), ('Free resume check', request.path)])
    status = 200
    if request.method == 'POST':
        file = request.FILES.get('resume')
        if not file:
            context['error'] = 'Choose a file to check.'
        elif file.size > MAX_RESUME_BYTES:
            context['error'] = 'This file is bigger than 5 MB. Check a smaller PDF or .docx.'
        elif _resume_check_limited(request):
            context['error'] = "You've checked a lot of files. Please try again later."
            status = 429
        else:
            kind = sniff_type(file)
            if kind == 'doc':
                context['error'] = ("This is an older Word file (.doc), which we can't read. In Word or Google "
                                    "Docs, choose Save As or Download and pick .docx or PDF, then check that.")
            elif kind not in ('pdf', 'docx'):
                context['error'] = "This file isn't a PDF or Word (.docx) document, so we can't read it."
            else:
                read = read_resume(file, kind)
                context['findings'] = check_resume(read.text, read.pages, read.has_picture, layout=read.layout)
                context['checked'] = True
                from .middleware import record_tool_use
                record_tool_use('resume_check')  # totals only; nothing from the resume is kept
    return render(request, 'screens/resume_check.html', context, status=status)


def resume_uploads_left(user):
    """Uploads this member has left. Every upload counts, even if its file was later purged."""
    profile = getattr(user, 'profile', None)
    if profile is None:
        return 0
    used = SkillProfile.objects.filter(user=user, source='resume_upload').count()
    return max(profile.resume_upload_limit - used, 0)


@member_required
def skills_view(request):
    """Screen 5: Skills Profile — shows extracted skills for review."""
    sp_id = request.session.get('skill_profile_id')
    if not sp_id:
        return redirect('resume')

    sp = get_object_or_404(SkillProfile, id=sp_id, user=request.user)

    if request.method == 'POST':
        # Skills the member kept (unticked ones are removed), plus any they typed in
        allowed = set(sp.extracted_skills)
        kept = [s for s in request.POST.getlist('skills') if s in allowed]
        seen = {s.lower() for s in kept}
        for s in clean_skill_list(request.POST.get('add_skills', '')):
            if s.lower() not in seen:
                seen.add(s.lower())
                kept.append(s)
        if not kept:
            return render(request, 'screens/skills.html', {
                'skills': sp.extracted_skills,
                'resume_warning': 'Keep or add at least one skill so we can run a match.',
                'resume_check': request.session.get('resume_check'),
            })
        sp.extracted_skills = kept
        sp.save()

        # Run matching — use target title + credential to bias results
        gr = GapReport.objects.create(
            user=request.user,
            skill_profile=sp,
            results=match_skill_profile(sp, request.user.profile.target_sectors),
            matcher_version=MATCHER_VERSION,
        )
        request.session['gap_report_id'] = str(gr.id)
        return redirect('results')

    return render(request, 'screens/skills.html', {
        'skills': sp.extracted_skills,
        'source_label': 'Resume upload (beta)' if sp.source == 'resume_upload' else 'Your skills',
        'resume_warning': request.session.pop('resume_warning', None),
        # Few skills read from an uploaded resume usually means its layout blocked the reader
        'low_read': sp.source == 'resume_upload' and len(sp.extracted_skills) < LOW_READ_SKILLS,
        'resume_check': request.session.get('resume_check'),
    })


MAX_SKILLS_ADDED_AT_ONCE = 10
LOW_READ_SKILLS = 6  # a readable resume usually gives 10 or more


def post_or_redirect(to):
    """A form-only page opened by address (e.g. after signing in from ?next=) goes to `to`, not a blank 405."""
    def decorator(view):
        from functools import wraps

        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.method != 'POST':
                return redirect(to)
            return view(request, *args, **kwargs)
        return wrapped
    return decorator


@member_required
@post_or_redirect('results')
def add_skills_view(request):
    """'I have these' on a match card (Banks, 2026-10-23): a skill missing from the resume isn't a skill the
    member lacks, since people tailor resumes to each role. Adds the ticked skills and re-runs the match.
    Only that role's own skill names are accepted, so nothing else can be written into the profile."""
    gr = None
    gr_id = request.session.get('gap_report_id')
    if gr_id:
        gr = GapReport.objects.filter(id=gr_id, user=request.user).first()
    if gr is None:
        gr = GapReport.objects.filter(user=request.user).order_by('-created_at').first()
    if gr is None:
        return redirect('resume')
    job = JobTitle.objects.filter(id=request.POST.get('job_id', '')).first()
    if job is None:
        return redirect('results')
    allowed = set(job.core_skills) | set(job.supporting_skills)
    added = [s for s in request.POST.getlist('skills') if s in allowed][:MAX_SKILLS_ADDED_AT_ONCE]
    sp = gr.skill_profile
    new = [s for s in added if s not in sp.extracted_skills]
    if not new:
        # Shown inside the card, where the member is looking
        return redirect(reverse('results') + f'?card={job.id}&note=none#job-{job.id}')
    sp.extracted_skills = list(sp.extracted_skills) + new
    sp.save()
    old = {r['job_id']: r['score'] for r in gr.results}
    rows = match_skill_profile(sp, request.user.profile.target_sectors)
    for row in rows:
        if old.get(row['job_id']) is not None and old[row['job_id']] != row['score']:
            row['previous_score'] = old[row['job_id']]
            row['previous_reason'] = 'added'
    new_gr = GapReport.objects.create(user=request.user, skill_profile=sp, results=rows,
                                      matcher_version=MATCHER_VERSION)
    request.session['gap_report_id'] = str(new_gr.id)
    messages.success(request, f'Added {len(new)} skill{"s" if len(new) != 1 else ""}: {", ".join(new)}. '
                              'Your scores are updated. Add them to your resume too, so employers see them.')
    return redirect(reverse('results') + f'?card={job.id}&note=added#job-{job.id}')


@member_required
def results_view(request):
    """Screen 6: Results with match scores and gaps."""
    gr_id = request.session.get('gap_report_id')
    if gr_id:
        gr = get_object_or_404(GapReport, id=gr_id, user=request.user)
    else:
        gr = GapReport.objects.filter(user=request.user).order_by('-created_at').first()
        if not gr:
            return redirect('resume')
        request.session['gap_report_id'] = str(gr.id)
    results = gr.results

    strong = [r for r in results if r['band'] == 'strong']
    close = [r for r in results if r['band'] == 'close']
    near_miss = [r for r in results if r['band'] == 'not_shown']

    # A public link exists only once the member asks for one (share_link_view)
    existing = ShareToken.objects.live().filter(user=request.user, gap_report=gr).first()
    share_token = existing.token if existing else None

    # Fetch live jobs from Canada Job Bank based on matched titles
    live_jobs = []
    search_terms = []
    for r in (strong + close)[:3]:
        title = r.get('job_title', '')
        if title:
            search_terms.append(title)

    # Use the user's city for location filter
    user_city = ""
    try:
        user_city = request.user.profile.city
    except Exception:
        pass

    # Search Job Bank for each matched title (results are cached, so this is fast on reload)
    from .jobbank import fallback_terms
    seen_jobs = set()
    for term in search_terms[:3]:
        candidates = [term] + fallback_terms(term)
        for candidate in candidates:
            try:
                results_jb = jb_search(candidate, location=user_city, max_results=4)
            except Exception:
                continue
            for j in verified_only(results_jb):
                key = j.get('job_number') or j.get('title')
                if key and key not in seen_jobs:
                    seen_jobs.add(key)
                    live_jobs.append(j)
            if len(live_jobs) >= 8:
                break
        if len(live_jobs) >= 8:
            break

    # Directory of opted-in members who share at least one of the user's sectors
    my_sectors = set(request.user.profile.target_sectors or [])
    directory_members = [
        p for p in directory_profiles()
        .exclude(user=request.user).select_related('user')
        if my_sectors & set(p.target_sectors or [])
    ]
    directory_members = random.sample(directory_members, min(3, len(directory_members)))

    new_to_work = is_new_to_work(gr.skill_profile)
    first_jobs = first_job_cards(results, my_sectors) if new_to_work else []

    return render(request, 'screens/results.html', {
        'new_to_work': new_to_work,
        'first_jobs': first_jobs,
        'strong': strong,
        'close': close,
        'near_miss': near_miss,
        'total_skills': len(gr.skill_profile.extracted_skills),
        'share_token': share_token,
        'live_jobs': live_jobs[:8],
        'user_city': user_city,
        'directory_members': directory_members,
        'rescored_at': gr.rescored_at,
        'newsletter_text': NEWSLETTER_CONSENT_TEXT,
        'newsletter_subscribed': newsletter.is_subscribed(request.user),
    })


EMAIL_REPORT_LIMIT = 5  # report emails per member per hour


@member_required
@post_or_redirect('results')
def email_report_view(request):
    """Email the member a copy of their results. The newsletter box is separate and
    optional: the report sends whether or not it is ticked (CASL)."""
    gr_id = request.session.get('gap_report_id')
    gr = (GapReport.objects.filter(id=gr_id, user=request.user).first() if gr_id else None) \
        or GapReport.objects.filter(user=request.user).order_by('-created_at').first()
    if not gr:
        return redirect('resume')
    if request.POST.get('newsletter') == 'on':
        newsletter.subscribe(request.user, newsletter.SOURCE_EMAIL_REPORT)
    if throttle.is_limited('email_report', request.user.pk, EMAIL_REPORT_LIMIT):
        messages.info(request, "We've already sent your report a few times this hour. Please check your inbox, or try again later.")
        return redirect('results')
    throttle.hit('email_report', request.user.pk, 60 * 60)
    try:
        newsletter.send_report(request.user, gr)
    except Exception:
        logging.getLogger(__name__).exception('Report email failed for user %s', request.user.pk)
        messages.info(request, "Sorry, we couldn't send the email just now. Please try again in a few minutes.")
        return redirect('results')
    messages.success(request, f"We've emailed your report to {request.user.email}.")
    return redirect('results')


@member_required
def cta_view(request):
    """Old Employment Accelerator screen. The Accelerator is off the app (Banks, 2026-10-24),
    so old links and bookmarks land on results."""
    return redirect('results')


def _profile_context(user, **extra):
    profile = user.profile
    ctx = {
        'profile': profile,
        'latest_skills': SkillProfile.objects.filter(user=user).order_by('-created_at').first(),
        'has_results': GapReport.objects.filter(user=user).exists(),
        'journey_label': JOURNEY_LABELS.get(profile.journey_stage, ''),
        'sector_labels': [SECTOR_MAP.get(s, s) for s in profile.target_sectors],
        'newsletter_subscribed': newsletter.is_subscribed(user),
        'newsletter_text': NEWSLETTER_CONSENT_TEXT,
    }
    ctx.update(extra)
    return ctx


@member_required
def profile_view(request):
    """My profile: account details, resume/skills, directory profile, Talent Pool."""
    profile = request.user.profile
    if request.method == 'POST' and request.POST.get('section') == 'account':
        user = request.user
        first = request.POST.get('first_name', '').strip()
        city = request.POST.get('city', '').strip()
        country = request.POST.get('country', '').strip()
        errors = {}
        last = request.POST.get('last_name', '').strip()
        if not first:
            errors['first_name'] = 'Type your first name.'
        elif name_problem(first):
            errors['first_name'] = name_problem(first)
        if name_problem(last):
            errors['last_name'] = name_problem(last)
        if not city:
            errors['city'] = 'Type your city.'
        if not country:
            errors['country'] = 'Type your country.'
        for field, value in (('first_name', first), ('last_name', last), ('city', city), ('country', country)):
            if len(value) > MAX_NAME_LENGTH:
                errors[field] = f'Use {MAX_NAME_LENGTH} characters or fewer.'
        if errors:
            return render(request, 'screens/profile.html', _profile_context(user, account_errors=errors))
        user.first_name = first
        user.last_name = last
        user.save(update_fields=['first_name', 'last_name'])
        profile.city = city
        profile.country = country
        profile.save(update_fields=['city', 'country'])
        return render(request, 'screens/profile.html', _profile_context(user, account_saved=True))
    if request.method == 'POST' and request.POST.get('section') == 'newsletter':
        if request.POST.get('newsletter') == 'on':
            newsletter.subscribe(request.user, newsletter.SOURCE_PROFILE)
        else:
            newsletter.unsubscribe(request.user)
        return render(request, 'screens/profile.html', _profile_context(request.user, newsletter_saved=True))
    if request.method == 'POST':
        profile.show_in_directory = request.POST.get('show_in_directory') == 'on'
        profile.professional_headline = request.POST.get('professional_headline', '').strip()
        profile.bio = request.POST.get('bio', '').strip()
        linkedin = request.POST.get('linkedin_url', '').strip()
        if linkedin and not SAFE_URL_RE.match(linkedin):
            return render(request, 'screens/profile.html', _profile_context(
                request.user, link_error='Enter a full web address starting with https://'))
        profile.linkedin_url = linkedin
        profile.open_to_referrals = request.POST.get('open_to_referrals') == 'on'
        profile.save()
        return render(request, 'screens/profile.html', _profile_context(request.user, saved=True))
    return render(request, 'screens/profile.html', _profile_context(request.user))


@member_required
@post_or_redirect('profile')
def delete_account_view(request):
    """Delete the member's account and data, after they tick the confirmation and enter their password."""
    if request.POST.get('confirm_delete') != '1':
        return render(request, 'screens/profile.html', _profile_context(
            request.user, delete_error="Tick the box to confirm, so nothing is deleted by accident."))
    if not request.user.check_password(request.POST.get('password', '')):
        return render(request, 'screens/profile.html', _profile_context(
            request.user, delete_error="That password isn't right, so nothing was deleted."))
    user = request.user
    logout(request)
    delete_member(user)
    return render(request, 'screens/account_deleted.html')


def newsletter_unsubscribe_view(request, token):
    """Unsubscribe link in every newsletter. CASL: it must keep working, so it never
    expires, and it needs no sign-in. GET asks, POST unsubscribes (so email scanners
    that open links don't unsubscribe people)."""
    try:
        user_id = signing.loads(token, salt=newsletter.UNSUBSCRIBE_SALT)
    except signing.BadSignature:
        raise Http404
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        newsletter.unsubscribe(user)
        return render(request, 'screens/newsletter_unsubscribed.html')
    return render(request, 'screens/newsletter_unsubscribe.html')


def feedback_emails_off_view(request, token):
    """Opt-out link in the "share your experience" email (core/feedback.py). Like the newsletter
    unsubscribe: never expires, no sign-in, GET asks and POST turns it off."""
    from . import feedback
    try:
        user_id = signing.loads(token, salt=feedback.FEEDBACK_OFF_SALT)
    except signing.BadSignature:
        raise Http404
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        feedback.turn_off(user)
        return render(request, 'screens/feedback_emails_off_done.html')
    return render(request, 'screens/feedback_emails_off.html')


@member_required
def my_resume_view(request):
    """A member downloads their own latest resume. No one else can: there is no public URL."""
    sp = (SkillProfile.objects.filter(user=request.user).exclude(resume_file='')
          .exclude(resume_file=None).order_by('-created_at').first())
    if not sp or not sp.resume_file.storage.exists(sp.resume_file.name):
        raise Http404
    return FileResponse(sp.resume_file.open('rb'), as_attachment=True,
                        filename=f'my-resume{os.path.splitext(sp.resume_file.name)[1]}')


DIRECTORY_PAGE_SIZE = 24
# Directory pages and member profiles one member can open in an hour. Plenty for browsing; it stops
# a free account paging through every profile (/network/1/, /network/2/...) to copy the directory.
DIRECTORY_VIEWS_PER_HOUR = 150


def _directory_limited(request):
    return throttle.hit('directory', request.user.pk, 60 * 60) > DIRECTORY_VIEWS_PER_HOUR


def _directory_429(request):
    return render(request, 'screens/directory_limited.html', status=429)


@member_required
def network_view(request):
    """Community directory — opt-in members, filterable by sector."""
    if _directory_limited(request):
        return _directory_429(request)
    selected_sector = request.GET.get('sector', '')
    qs = directory_profiles().exclude(user=request.user).select_related('user')
    sector_ok = selected_sector in dict(SECTOR_CHOICES)

    members = []
    for p in qs.order_by('-created_at'):
        # Filtered in Python: SQLite has no JSON "contains" lookup
        if sector_ok and selected_sector not in (p.target_sectors or []):
            continue
        sectors = [SECTOR_MAP.get(s, s) for s in p.target_sectors] if p.target_sectors else []
        top_sector = sectors[0] if sectors else '—'
        members.append({
            'user': p.user,
            'profile': p,
            # Never fall back to the username: it is the member's email address
            'first_name': p.user.first_name or 'A BCN member',
            'headline': p.professional_headline or top_sector,
            'sectors': sectors[:2],
            'city': p.city,
            'journey_stage': p.get_journey_stage_display() if p.journey_stage else '',
            'open_to_referrals': p.open_to_referrals,
        })

    # Which of these has the viewer already connected/requested with?
    my_username = request.user.username
    connected = set()
    for c in MemberConnection.objects.filter(requester=request.user).select_related('target'):
        connected.add(c.target.username)

    # One page at a time, so nobody can copy the whole directory in one request
    page = Paginator(members, DIRECTORY_PAGE_SIZE).get_page(request.GET.get('page'))

    return render(request, 'screens/network.html', {
        'members': page.object_list,
        'page': page,
        'selected_sector': selected_sector,
        'sectors': [{'id': k, 'name': v} for k, v in SECTOR_CHOICES],
        'connected': connected,
        'my_username': my_username,
    })


@member_required
def member_view(request, user_id):
    """Individual member profile."""
    if _directory_limited(request):
        return _directory_429(request)
    user = get_object_or_404(User, id=user_id)
    profile = get_object_or_404(directory_profiles(), user=user)

    sectors = [SECTOR_MAP.get(s, s) for s in profile.target_sectors] if profile.target_sectors else ['—']
    connected = MemberConnection.objects.filter(requester=request.user, target=user).exists()

    return render(request, 'screens/member.html', {
        'member_user': user,
        'profile': profile,
        'first_name': user.first_name or 'A BCN member',
        'headline': profile.professional_headline or sectors[0],
        'sectors': sectors,
        'city': profile.city or 'Canada',
        'journey_stage': profile.get_journey_stage_display() if profile.journey_stage else '',
        'open_to_referrals': profile.open_to_referrals,
        'connected': connected,
        'safe_linkedin': profile.linkedin_url if SAFE_URL_RE.match(profile.linkedin_url or '') else '',
    })


@member_required
def connect_view(request, user_id):
    """Send a connection request to another member."""
    if request.method != 'POST':
        return redirect('network')
    target = get_object_or_404(User, id=user_id)
    get_object_or_404(directory_profiles(), user=target)
    if target == request.user:
        return redirect('network')

    message = request.POST.get('message', '').strip()[:500]
    MemberConnection.objects.update_or_create(
        requester=request.user,
        target=target,
        defaults={'status': 'requested', 'message': message},
    )
    next_url = request.POST.get('next')
    if not next_url or not url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = f'/network/{target.id}/'
    return redirect(next_url)


@member_required
@require_POST
def share_link_view(request):
    """Turn the public link for the member's current report on (returns its URL) or off."""
    gr_id = request.session.get('gap_report_id')
    gr = get_object_or_404(GapReport, id=gr_id, user=request.user) if gr_id else None
    if request.POST.get('action') == 'off':
        ShareToken.objects.filter(user=request.user, is_active=True).update(is_active=False)
        return JsonResponse({'active': False})
    if not gr:
        return JsonResponse({'error': 'No report to share'}, status=404)
    st = ShareToken.objects.live().filter(user=request.user, gap_report=gr).first()
    if not st:
        st = ShareToken.objects.create(user=request.user, gap_report=gr,
                                       token=f"bcn-{secrets.token_urlsafe(32)}")
    return JsonResponse({'active': True, 'url': request.build_absolute_uri(f'/results/{st.token}/')})


def share_view(request, token):
    """Public share page — no login required. Shows only match titles and scores:
    no gaps, missing certifications, skills, email or contact details."""
    st = get_object_or_404(ShareToken.objects.live(), token=token)
    st.view_count += 1
    st.save(update_fields=['view_count'])

    gr = st.gap_report
    results = gr.results
    strong = [r for r in results if r['band'] == 'strong'][:3]
    close = [r for r in results if r['band'] == 'close'][:3]

    # Never fall back to the username: it is the member's email address
    first_name = st.user.first_name or 'A BCN member'

    response = render(request, 'screens/share.html', {
        'first_name': first_name,
        'strong': strong,
        'close': close,
        'token': token,
    })
    # Keep shared results out of search engines
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response


API_JOBS_PER_MINUTE = 20


def api_search_jobs(request):
    """JSON API for signed-in members: GET /api/jobs/?q=nurse&loc=Calgary&max=10"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Sign in to search jobs'}, status=401)
    if throttle.hit('api-jobs', request.user.pk, 60) > API_JOBS_PER_MINUTE:
        return JsonResponse({'error': 'Too many searches. Try again in a minute.'}, status=429)
    keyword = request.GET.get('q', '').strip()
    location = request.GET.get('loc', '').strip()
    max_param = request.GET.get('max', '10')
    max_results = min(int(max_param), 20) if max_param.isdigit() else 10

    if not keyword:
        return JsonResponse({'error': 'Provide a search term via ?q='}, status=400)

    try:
        jobs = jb_search(keyword, location=location, max_results=max_results)
    except Exception:
        logging.getLogger(__name__).exception('Job Bank search failed')
        return JsonResponse({'error': 'Job Bank is not answering right now. Please try again later.'}, status=502)

    jobs = verified_only(jobs)
    return JsonResponse({'jobs': jobs, 'count': len(jobs)})


# ─── Knowledge base seed command ───
def seed_knowledge_base():
    """Seed the database with job titles from the product brief."""
    JOBS = [
        # Finance
        {'id': 'aml_analyst', 'sector': 'finance', 'title': 'AML Analyst', 'tier': 3,
         'core_skills': ['Transaction monitoring', 'KYC/KYB', 'Risk assessment', 'FINTRAC knowledge', 'Case management'],
         'supporting_skills': ['Excel', 'Report writing', 'Stakeholder communication'],
         'missing_certifications': ['CAMS'],
         'terminology_gap': '"Compliance Officer" or "MLRO" abroad = entry-level "AML Analyst" in Canada',
         'recommended_actions': ['Free FINTRAC online course', 'Interview prep', 'CAMS certification (helps, not required at analyst level)'],
         'max_score_without_cert': 70,
         'newcomer_typically_has': ['Transaction monitoring', 'KYC', 'Risk assessment'],
         'newcomer_typically_missing': ['FINTRAC knowledge', 'CAMS certification', 'Canadian AML legislation', 'Verafin software']},

        {'id': 'financial_analyst', 'sector': 'finance', 'title': 'Financial / Accounting Analyst', 'tier': 2,
         'core_skills': ['Financial reporting', 'IFRS standards', 'Excel (advanced)', 'Variance analysis', 'CPA enrollment'],
         'supporting_skills': ['Power BI', 'SAP or JD Edwards', 'Stakeholder communication'],
         'missing_certifications': ['CPA designation'],
         'terminology_gap': '"Accountant" in Nigeria = "Financial Analyst" or "Accounting Associate" in Canada. ICAN → CPA pathway: ICAN members exempt from all CPA PEP modules under MOU',
         'recommended_actions': ['CPA enrollment (ICAN MOU if applicable)', 'Power BI (free Microsoft cert)', 'IFRS basics'],
         'max_score_without_cert': 70},

        {'id': 'business_analyst', 'sector': 'finance', 'title': 'Business Analyst', 'tier': 3,
         'core_skills': ['Requirements gathering', 'Process documentation', 'Agile/Scrum', 'Jira', 'Stakeholder management'],
         'supporting_skills': ['SQL basics', 'Excel', 'Report writing'],
         'missing_certifications': ['Agile/Scrum certification'],
         'terminology_gap': '"Systems Analyst" abroad = "Business Analyst" in Canada',
         'recommended_actions': ['Scrum certification', 'Free Jira training (Atlassian)', 'SQL on Kaggle'],
         'max_score_without_cert': 70},

        # Technology
        {'id': 'data_analyst', 'sector': 'technology', 'title': 'Data Analyst', 'tier': 3,
         'core_skills': ['SQL (advanced)', 'Power BI or Tableau', 'Domain expertise in target industry', 'Portfolio of projects'],
         'supporting_skills': ['Python', 'Excel', 'Data storytelling'],
         'missing_certifications': [],
         'recommended_actions': ['Google Data Analytics Certificate', 'Power BI (free)', 'SQL on Kaggle', 'Domain-specific portfolio project'],
         'max_score_without_cert': 100,
         'special_warning': 'This role has a low barrier to entry on paper but is one of the hardest to land without domain expertise. We recommend targeting analyst roles within your existing industry first.'},

        {'id': 'software_developer', 'sector': 'technology', 'title': 'Software Developer', 'tier': 1,
         'core_skills': ['Python or Java', 'Cloud platform (AWS/Azure/GCP)', 'Git/version control', 'Agile'],
         'supporting_skills': ['REST APIs', 'Code review', 'Open source contributions'],
         'missing_certifications': ['AWS or Azure certification'],
         'recommended_actions': ['AWS or Azure free cert', 'GitHub portfolio', 'Open source contributions'],
         'max_score_without_cert': 70},

        {'id': 'it_support', 'sector': 'technology', 'title': 'IT Support / Desktop Analyst', 'tier': 1,
         'core_skills': ['Windows OS', 'Microsoft 365', 'Ticketing systems (ServiceNow or Zendesk)', 'ITIL'],
         'supporting_skills': ['Active Directory', 'Customer service', 'Troubleshooting'],
         'missing_certifications': ['CompTIA A+', 'ITIL Foundation'],
         'recommended_actions': ['CompTIA A+', 'ITIL Foundation', 'Microsoft 365 Fundamentals (free)'],
         'max_score_without_cert': 70},

        # UX/UI
        {'id': 'ux_designer', 'sector': 'ux_ui', 'title': 'UX Designer / Product Designer', 'tier': 3,
         'core_skills': ['Figma', 'Portfolio of 3-5 case studies', 'User research', 'Acceptance criteria writing'],
         'supporting_skills': ['Design thinking', 'Wireframing', 'Stakeholder presentation'],
         'missing_certifications': [],
         'terminology_gap': '"Graphics Designer" ≠ "UX Designer" in Canada — UX requires research + process documentation',
         'recommended_actions': ['Build Figma portfolio', 'Write case studies', 'Active LinkedIn', 'Portfolio review through BCN community'],
         'max_score_without_cert': 100},

        # Customer Success
        {'id': 'customer_success_manager', 'sector': 'customer_success', 'title': 'Customer Success Manager', 'tier': 3,
         'core_skills': ['CRM software (Salesforce or HubSpot)', 'Relationship management', 'Churn metrics', 'Health score tracking', 'SaaS knowledge'],
         'supporting_skills': ['Account management', 'Retention strategy', 'Client communication'],
         'missing_certifications': ['Salesforce Trailhead certification'],
         'terminology_gap': '"Client Relationship Manager" or "Account Officer" abroad = "Customer Success Manager" in Canada',
         'recommended_actions': ['Salesforce free Trailhead cert', 'HubSpot CRM course (free)', 'Target referrals over cold applications'],
         'max_score_without_cert': 70},

        # Engineering
        {'id': 'mechanical_civil_engineer', 'sector': 'engineering', 'title': 'Mechanical / Civil Engineer', 'tier': 2,
         'core_skills': ['P.Eng designation (Engineers Canada)', 'Canadian building codes', 'Provincial regulatory standards'],
         'supporting_skills': ['AutoCAD', 'Project management', 'Technical writing'],
         'missing_certifications': ['P.Eng designation'],
         'recommended_actions': ['WES credential assessment', 'EIT registration', 'APEGA or provincial engineering association membership', 'Supervised experience → P.Eng exam'],
         'max_score_without_cert': 70},

        # Education
        {'id': 'teacher_educator', 'sector': 'education', 'title': 'Teacher / Educator', 'tier': 2,
         'core_skills': ['Provincial teaching certification (OCT/ATA)', 'Canadian curriculum standards', 'Classroom management'],
         'supporting_skills': ['ECE certification', 'Special education', 'Educational technology'],
         'missing_certifications': ['Provincial teaching certification'],
         'recommended_actions': ['WES credential assessment', 'Provincial teaching cert application', 'Substitute teaching as entry point'],
         'max_score_without_cert': 70},

        # Legal
        {'id': 'legal_assistant', 'sector': 'legal', 'title': 'Legal Assistant / Paralegal', 'tier': 2,
         'core_skills': ['Legal research (CanLII)', 'McGill Guide citation format', 'Document preparation', 'Client intake'],
         'supporting_skills': ['Case management software', 'Billing and trust accounting', 'E-filing'],
         'missing_certifications': ['NCA assessment (for lawyers)', 'Law Society paralegal licence'],
         'recommended_actions': ['NCA assessment', 'Law Society of Ontario paralegal licence', 'CanLII training'],
         'max_score_without_cert': 70},

        # HR
        {'id': 'hr_generalist', 'sector': 'human_resources', 'title': 'HR Generalist', 'tier': 3,
         'core_skills': ['HRIS (Workday, BambooHR, or similar)', 'Canadian employment law', 'Recruitment/ATS systems', 'Compensation & benefits'],
         'supporting_skills': ['Employee relations', 'Performance management', 'Diversity & inclusion'],
         'missing_certifications': ['CPHR (Certified Professional in Human Resources)'],
         'terminology_gap': '"HR Manager" abroad may map to "HR Coordinator" or "HR Generalist" in Canada',
         'recommended_actions': ['CPHR certification pathway', 'Learn your provincial employment standards', 'Gain ATS/HRIS experience'],
         'max_score_without_cert': 70},

        # Marketing
        {'id': 'digital_marketing', 'sector': 'marketing', 'title': 'Digital Marketing Specialist', 'tier': 3,
         'core_skills': ['Google Ads', 'Meta Ads', 'SEO/SEM', 'Google Analytics', 'Email marketing'],
         'supporting_skills': ['Content strategy', 'Social media management', 'Copywriting'],
         'missing_certifications': ['Google Ads certification', 'HubSpot Inbound'],
         'recommended_actions': ['Google Ads certification (free)', 'HubSpot certifications (free)', 'Build portfolio with measurable results'],
         'max_score_without_cert': 70},
    ]

    for job_data in JOBS:
        JobTitle.objects.update_or_create(
            id=job_data['id'],
            defaults=job_data,
        )

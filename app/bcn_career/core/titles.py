"""What's my job called in Canada? (Banks, 2026-11-21: free tools plan, tool 2)

A public search plus one page per title in TITLE_EQUIVALENTS, so people who search for their old title
find the name Canadian employers use and the roles it matches in the career app.
Same rules as the rest of the app: no salaries, no figures, no immigration or NOC advice.
Add a title by adding it to TITLE_EQUIVALENTS in normalize.py; its page and sitemap entry follow.
"""
import re
from functools import lru_cache

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .models import JobTitle
from .faq import breadcrumb_schema, job_title_faq, seo_title
from .normalize import TITLE_EQUIVALENTS, describe_title, find_title
from .skills_by_role import NOT_PUBLIC, role_slug

MAX_QUERY = 80
# Words that keep their capitals in a sentence-case title
ACRONYMS = {'ai': 'AI', 'qa': 'QA', 'cdl': 'CDL', 'it': 'IT', 'hr': 'HR', 'hse': 'HSE', 'haccp': 'HACCP',
            'grc': 'GRC', 'mlops': 'MLOps', 'devops': 'DevOps'}


def display_name(phrase):
    """'qa engineer' -> 'QA engineer': sentence case, acronyms kept."""
    words = [ACRONYMS.get(w, w) for w in phrase.split()]
    if words and words[0] == words[0].lower():
        words[0] = words[0][:1].upper() + words[0][1:]
    return ' '.join(words)


def slugify_title(phrase):
    return re.sub(r'[^a-z0-9]+', '-', phrase.lower()).strip('-')


@lru_cache(maxsize=1)
def entries():
    """One page per TITLE_EQUIVALENTS entry, named after its first (fullest) title. Sorted A to Z."""
    out = []
    for i, entry in enumerate(TITLE_EQUIVALENTS):
        phrase = entry[0][0]
        out.append({'index': i, 'slug': slugify_title(phrase), 'name': display_name(phrase),
                    'canadian_title': entry[1],
                    'aliases': [display_name(p) for p in entry[0][1:] if len(p) > 3]})
    return sorted(out, key=lambda e: e['name'].lower())


def _by_slug():
    return {e['slug']: e for e in entries()}


def title_urls():
    """Every title page, for the sitemap."""
    return [reverse('job_title', args=[e['slug']]) for e in entries()]


def job_titles_view(request):
    q = ' '.join(request.GET.get('q', '').split())[:MAX_QUERY]
    not_found = False
    if q:
        i = find_title(q)
        if i is not None:
            slug = next(e['slug'] for e in entries() if e['index'] == i)
            return redirect('job_title', slug=slug)
        not_found = True
    return render(request, 'screens/job_titles.html', {
        'q': q, 'not_found': not_found, 'entries': entries(),
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ("What's my job called in Canada?", request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': "What's your job called in Canada? A free lookup from Black Catalyst Network:",
    })


def job_title_view(request, slug):
    entry = _by_slug().get(slug)
    if entry is None:
        raise Http404
    info = describe_title(entry['index'], entry['name'])
    found = {j.id: j for j in JobTitle.objects.filter(id__in=info['job_ids'])}
    roles = [found[i] for i in info['job_ids'] if i in found]
    from .work_while_you_qualify import has_page, page_url
    for r in roles:  # each role links to its public skills page, and to its licence page if it has one
        r.skills_slug = '' if r.id in NOT_PUBLIC else role_slug(r.id)
        r.qualify_url = page_url(r.id) if has_page(r.id) else ''
    return render(request, 'screens/job_title.html', {
        'entry': entry, 'info': info, 'roles': roles,
        'page_title': seo_title(f'What is "{entry["name"]}" called in Canada?',
                                f'{entry["name"]}: what it\'s called in Canada', f'{entry["name"]} in Canada'),
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ("What's my job called in Canada?", reverse('job_titles')),
            (entry['name'], request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': f"What {entry['name']} is called in Canada, from Black Catalyst Network:",
        'faq_schema': job_title_faq(entry['name'], info['canadian_title'], info['note']),
    })

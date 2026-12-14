"""Skills employers ask for, by role (Banks, 2026-12-05: free tools plan, tool 4)

One public page per role in the career app, built from the same role files the matcher scores against
(core skills, supporting skills, certificates, ways to build them), so people who search for
"<role> skills in Canada" land on a page that leads into the app.
Same rules as the other tool pages: no salaries, no figures, no immigration or NOC advice.
A role added to seed_jobs gets its page and sitemap entry automatically.
"""
import re

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .faq import FREE_TOOLS, breadcrumb_schema, faq_schema, free_tool_schema, seo_title
from .models import JobTitle
from .normalize import TITLE_EQUIVALENTS, find_title

MAX_QUERY = 80

# Kept off the public tool pages: these roles are about immigration itself, and tool pages never touch
# immigration advice. They still work as usual inside the app.
NOT_PUBLIC = {'immigration_consultant', 'immigration_case_worker'}

# Group headings in sentence case, the top member fields first (finance, tech, health)
SECTOR_HEADINGS = [
    ('finance', 'Finance, banking and AML'),
    ('technology', 'Technology'),
    ('health_community', 'Health, care and community'),
    ('ai', 'AI and machine learning'),
    ('risk_privacy', 'Risk and privacy'),
    ('insurance_accounting', 'Insurance and accounting'),
    ('human_resources', 'Human resources'),
    ('marketing', 'Marketing and communications'),
    ('product_marketing', 'Product marketing and management'),
    ('customer_success', 'Customer success'),
    ('ux_ui', 'UX and UI design'),
    ('public_sector', 'Government and public sector'),
    ('legal', 'Legal'),
    ('education', 'Education'),
    ('engineering', 'Engineering'),
    ('science_agriculture', 'Science, environment and agriculture'),
    ('supply_chain', 'Supply chain and logistics'),
    ('transport_manufacturing', 'Transport, warehousing and manufacturing'),
    ('retail_hospitality', 'Retail, hospitality, sales and own business'),
    ('creative_language', 'Creative, language and media'),
]


def role_slug(job_id):
    return job_id.replace('_', '-')


def role_name(title):
    """'Physician (internationally trained)' -> 'Physician': the page is for anyone heading into the role."""
    return re.sub(r'\s*\(internationally trained\)', '', title).strip()


def short_role_name(title):
    """'Data Scientist / Machine Learning Developer' -> 'Data Scientist': for page titles and descriptions,
    which search engines cut off when they run long."""
    name = re.sub(r'\s*\([^)]*\)', '', role_name(title)).strip()
    return name.split(' / ')[0].strip()


def public_note(text):
    """Role notes without any sentence that names a NOC code (tool pages give no NOC advice)."""
    sentences = re.split(r'(?<=[.!?])\s+', (text or '').strip())
    return ' '.join(s for s in sentences if s and not re.search(r'\bNOC\b', s))


def public_roles():
    return JobTitle.objects.exclude(id__in=NOT_PUBLIC)


def role_urls():
    """Every role page, for the sitemap."""
    return [reverse('role_skills', args=[role_slug(i)]) for i in public_roles().values_list('id', flat=True)]


def _groups(jobs):
    by_sector = {}
    for j in jobs:
        by_sector.setdefault(j.sector, []).append({'slug': role_slug(j.id), 'name': role_name(j.title)})
    return [{'heading': heading, 'roles': sorted(by_sector[key], key=lambda r: r['name'].lower())}
            for key, heading in SECTOR_HEADINGS if key in by_sector]


def _search(q):
    """Roles whose name has every word typed, plus the roles a title from another country maps to."""
    words = q.lower().split()
    jobs = list(public_roles())
    hits = [j for j in jobs if all(w in j.title.lower() for w in words)]
    i = find_title(q)
    if i is not None:
        mapped = set(TITLE_EQUIVALENTS[i][2])
        hits += [j for j in jobs if j.id in mapped and j not in hits]
    return hits


def skills_index_view(request):
    q = ' '.join(request.GET.get('q', '').split())[:MAX_QUERY]
    jobs = public_roles()
    not_found = False
    if q:
        hits = _search(q)
        if len(hits) == 1:
            return redirect('role_skills', slug=role_slug(hits[0].id))
        if hits:
            jobs = hits
        else:
            not_found = True
    return render(request, 'screens/skills_by_role.html', {
        'q': q, 'not_found': not_found, 'groups': _groups(jobs),
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Skills by role', request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'The skills Canadian employers ask for, role by role. Free from Black Catalyst Network:',
        'tool_schema': free_tool_schema(settings.SITE_URL, request.path, *FREE_TOOLS['skills_by_role']),
    })


def title_equivalents_for(job_id):
    """Job titles from other countries that map to this role (TITLE_EQUIVALENTS), for linking the
    skills page back to the title lookup. Only relationships already in the data; none invented."""
    from .titles import entries
    by_index = {e['index']: e for e in entries()}
    return [by_index[i] for i, entry in enumerate(TITLE_EQUIVALENTS) if job_id in entry[2] and i in by_index]


def role_skills_view(request, slug):
    job_id = slug.replace('-', '_')
    if '_' in slug or job_id in NOT_PUBLIC:
        raise Http404
    job = JobTitle.objects.filter(id=job_id).first()
    if job is None:
        raise Http404
    name = role_name(job.title)
    notes = [n for n in (public_note(job.terminology_gap), public_note(job.special_warning)) if n]
    short = short_role_name(job.title)
    return render(request, 'screens/role_skills.html', {
        'job': job, 'name': name, 'notes': notes, 'short_name': short,
        'title_equivalents': title_equivalents_for(job.id),
        'page_title': seo_title(f'Skills needed for {short} jobs in Canada', f'{short} skills in Canada', short),
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Skills by role', reverse('skills_by_role')), (name, request.path)]),
        'work_while_you_qualify_url': qualify_page_url(job.id),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': f'The skills Canadian employers ask for in {name} jobs, from Black Catalyst Network:',
        'faq_schema': role_skills_faq(name, job.core_skills),
    })


def qualify_page_url(job_id):
    from .work_while_you_qualify import has_page, page_url
    return page_url(job_id) if has_page(job_id) else None


def role_skills_faq(name, core_skills):
    """One question and answer: the same skills the page lists first."""
    return faq_schema([(f'What skills do employers in Canada ask for in {name} jobs?',
                        f'The skills employers ask for most: {", ".join(core_skills)}.')])

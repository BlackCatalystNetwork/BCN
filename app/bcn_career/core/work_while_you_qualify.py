"""Work while you qualify (Banks, 2026-12-05: free tools plan, tool 3)

One public page per licensed role in core/bridges.py: what the licence takes, the roles people can start now
without one, and what to do while they wait. Built from the same role files the match card uses, so add a
licensed role to BRIDGES and its page and sitemap entry follow.
Same rules as the other tool pages: no salaries, no figures, no immigration or NOC advice.
"""
from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse

from .bridges import BRIDGES
from .faq import FREE_TOOLS, breadcrumb_schema, faq_schema, free_tool_schema, seo_title
from .models import JobTitle
from .skills_by_role import NOT_PUBLIC, SECTOR_HEADINGS, public_note, role_name, role_slug, short_role_name


def licensed_ids():
    """Licensed roles with a public page, in BRIDGES order."""
    return [i for i in BRIDGES if i not in NOT_PUBLIC]


def has_page(job_id):
    return job_id in BRIDGES and job_id not in NOT_PUBLIC


def page_url(job_id):
    return reverse('work_while_you_qualify_role', args=[role_slug(job_id)])


def qualify_urls():
    """Every profession page, for the sitemap."""
    found = set(JobTitle.objects.filter(id__in=licensed_ids()).values_list('id', flat=True))
    return [page_url(i) for i in licensed_ids() if i in found]


def article(name):
    return 'an' if name[:1].upper() in 'AEIOU' else 'a'


def index_view(request):
    jobs = {j.id: j for j in JobTitle.objects.filter(id__in=licensed_ids())}
    by_sector = {}
    for i in licensed_ids():
        if i in jobs:
            by_sector.setdefault(jobs[i].sector, []).append({'slug': role_slug(i), 'name': role_name(jobs[i].title)})
    groups = [{'heading': h, 'roles': by_sector[k]} for k, h in SECTOR_HEADINGS if k in by_sector]
    return render(request, 'screens/work_while_you_qualify.html', {
        'groups': groups,
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Work while you qualify', request.path)]),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'Waiting on a licence in Canada? Work you can start now, from Black Catalyst Network:',
        'tool_schema': free_tool_schema(settings.SITE_URL, request.path, *FREE_TOOLS['work_while_you_qualify']),
    })


def role_view(request, slug):
    job_id = slug.replace('-', '_')
    if '_' in slug or not has_page(job_id):
        raise Http404
    job = JobTitle.objects.filter(id=job_id).first()
    if job is None:
        raise Http404
    found = {j.id: j for j in JobTitle.objects.filter(id__in=BRIDGES[job_id])}
    options = [{'slug': '' if i in NOT_PUBLIC else role_slug(i), 'title': found[i].title, 'summary': found[i].summary}
               for i in BRIDGES[job_id] if i in found]
    name = role_name(job.title)
    short = short_role_name(job.title)
    return render(request, 'screens/work_while_you_qualify_role.html', {
        'page_title': seo_title(f'Jobs for internationally trained {short}s in Canada',
                                f'Internationally trained {short}s in Canada',
                                f'Internationally trained {short}s'),
        'a_short': f'{article(short)} {short}',
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Work while you qualify', reverse('work_while_you_qualify')),
            (name, request.path)]),
        'job': job, 'name': name, 'skills_slug': role_slug(job.id), 'a_name': f'{article(name)} {name}', 'options': options,
        'note': public_note(job.terminology_gap),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': f'Work you can start in Canada while you qualify as {article(name)} {name}, from Black Catalyst Network:',
        'faq_schema': faq_schema([(
            f'What work can I do in Canada while I qualify as {article(name)} {name}?',
            'Roles that need no licence, such as ' + ', '.join(o['title'] for o in options) + '.')]),
    })

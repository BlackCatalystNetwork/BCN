from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Case, F, IntegerField, Q, Value, When
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.http import urlencode

from core import throttle

from .forms import SuggestCompanyForm
from .models import AREAS, NORTH, PROVINCES, UNCHECKED_INDUSTRY, DirectoryEmployer, _wrap, norm_name

PAGE_SIZE = 30
# When "Hiring now" was last counted (from the job alerts behind the list file)
HIRING_SEEN = 'Oct 31 to Nov 12, 2026'
SUGGESTIONS_PER_HOUR = 5
SUGGESTIONS_PER_DAY = 20

VIEWS = [
    ('all', 'All employers', Q()),
    ('start', 'Start here', Q(size__in=['S', 'M', 'U'])),
    ('hiring', 'Hiring now', Q(openings__gt=0)),
    ('remote', 'Remote-friendly', Q(remote=True)),
    ('rural', 'Rural & northern', ~Q(work_sites='') | Q(provinces__contains=',YT,') | Q(provinces__contains=',NT,')
     | Q(provinces__contains=',NU,')),
]
SORTS = [('rec', 'Recommended'), ('hire', 'Most openings'), ('az', 'A to Z')]
KIND_ORDER = Case(When(kind='P', then=Value(0)), When(kind='A', then=Value(1)), default=Value(2), output_field=IntegerField())
SIZE_ORDER = Case(When(size='S', then=Value(0)), When(size='M', then=Value(1)), When(size='U', then=Value(2)),
                  default=Value(3), output_field=IntegerField())
HIRING_FIRST = Case(When(openings__gt=0, then=Value(0)), default=Value(1), output_field=IntegerField())
LINK_FIRST = Case(When(careers_url='', then=Value(1)), default=Value(0), output_field=IntegerField())


def _filters(request):
    g = request.GET
    f = {
        'q': ' '.join(g.get('q', '').split())[:80],
        'province': g.get('province', ''),
        'sector': g.get('sector', '')[:120],
        'kind': g.get('kind', ''),
        'area': g.get('area', ''),
        'view': g.get('view', 'all'),
        'sort': g.get('sort', 'rec'),
    }
    if f['province'] not in dict(PROVINCES) and f['province'] != 'REM':
        f['province'] = ''
    if f['kind'] not in ('P', 'A', 'G'):
        f['kind'] = ''
    if f['area'] not in dict(AREAS):
        f['area'] = ''
    if f['view'] not in [v[0] for v in VIEWS]:
        f['view'] = 'all'
    if f['sort'] not in dict(SORTS):
        f['sort'] = 'rec'
    return f


def _base(f):
    qs = DirectoryEmployer.objects.filter(status='listed')
    if f['q']:
        for word in f['q'].split()[:5]:
            qs = qs.filter(Q(name__icontains=word) | Q(industry__icontains=word) | Q(location__icontains=word)
                           | Q(description__icontains=word))
    if f['province'] == 'REM':
        qs = qs.filter(remote=True)
    elif f['province']:
        qs = qs.filter(provinces__contains=_wrap([f['province']]))
    if f['sector'] == 'CPG':
        qs = qs.filter(cpg=True)
    elif f['sector']:
        qs = qs.filter(sector=f['sector'])
    if f['kind']:
        qs = qs.filter(kind=f['kind'])
    if f['area']:
        qs = qs.filter(areas__contains=_wrap([f['area']]))
    return qs


def _query(f, **changes):
    params = {**f, **changes}
    return urlencode({k: v for k, v in params.items()
                      if v and not (k == 'view' and v == 'all') and not (k == 'sort' and v == 'rec')})


def directory_view(request):
    """Hiring across Canada: employers in every province and territory. Public, so it can be shared."""
    f = _filters(request)
    base = _base(f)
    views = [{'key': k, 'label': label, 'count': base.filter(q).count(), 'query': _query(f, view=k)}
             for k, label, q in VIEWS]
    qs = base.filter(dict((k, q) for k, _, q in VIEWS)[f['view']])
    if f['sort'] == 'az':
        qs = qs.order_by('name')
    elif f['sort'] == 'hire':
        qs = qs.order_by('-openings', 'name')
    else:
        order = [SIZE_ORDER] if f['view'] == 'start' else []
        qs = qs.order_by(*order, HIRING_FIRST, KIND_ORDER, LINK_FIRST, 'name')
    page = Paginator(qs, PAGE_SIZE).get_page(request.GET.get('page'))
    sectors = list(DirectoryEmployer.objects.filter(status='listed').exclude(sector='')
                   .values_list('sector', flat=True).distinct().order_by('sector'))
    if UNCHECKED_INDUSTRY in sectors:  # honest bucket, but not an industry: keep it last
        sectors.remove(UNCHECKED_INDUSTRY)
        sectors.append(UNCHECKED_INDUSTRY)
    from core.faq import breadcrumb_schema
    return render(request, 'directory/directory.html', {
        'f': f, 'page': page, 'views': views, 'provinces': PROVINCES, 'areas': AREAS, 'sectors': sectors,
        'unchecked_industry': UNCHECKED_INDUSTRY,
        'sorts': SORTS, 'hiring_seen': HIRING_SEEN,
        'breadcrumb_schema': breadcrumb_schema(settings.SITE_URL, [
            ('BCN career app', '/'), ('Hiring across Canada', request.path)]),
        'page_query': _query(f), 'filtered': any(f[k] for k in ('q', 'province', 'sector', 'kind', 'area')),
        'explore_tabs': _explore_tabs(),
        'share_url': settings.SITE_URL.rstrip('/') + request.path,
        'share_text': 'Employers hiring across Canada, from Black Catalyst Network:',
    })


def _explore_tabs():
    from core.views import EXPLORE_TABS
    return EXPLORE_TABS


def _record(data):
    """Adds the suggestion to the review queue, or counts it again if it's already there."""
    name_key = norm_name(data['name'])
    provinces = _wrap([data['province']])
    if DirectoryEmployer.objects.filter(norm_name=name_key, status='listed').exists():
        return 'listed'
    existing = DirectoryEmployer.objects.filter(norm_name=name_key, origin='suggested', provinces=provinces).first()
    if existing:
        DirectoryEmployer.objects.filter(pk=existing.pk).update(times_suggested=F('times_suggested') + 1)
        return 'counted'
    DirectoryEmployer.objects.create(
        name=data['name'], origin='suggested', status='pending', provinces=provinces,
        location=f"{data['city']}, {data['province']}", areas=_wrap(data['areas']),
        suggested_website=data['website'], suggestion_note=data['note'],
        times_suggested=1, suggested_at=timezone.now(),
    )
    return 'added'


def suggest_view(request):
    """Suggest a company. Nothing shows on the page until BCN checks it and lists it."""
    ip = throttle.client_ip(request)
    limited = (throttle.is_limited('directory-suggest-hour', ip, SUGGESTIONS_PER_HOUR)
               or throttle.is_limited('directory-suggest-day', ip, SUGGESTIONS_PER_DAY))
    sent = request.GET.get('sent')
    form = SuggestCompanyForm()
    if request.method == 'POST' and not limited:
        form = SuggestCompanyForm(request.POST)
        if form.is_valid():
            throttle.hit('directory-suggest-hour', ip, 3600)
            throttle.hit('directory-suggest-day', ip, 86400)
            result = 'added' if form.is_bot() else _record(form.cleaned_data)
            return redirect(f"{request.path}?sent={'listed' if result == 'listed' else '1'}")
    status = 429 if limited and request.method == 'POST' else 200
    return render(request, 'directory/suggest.html', {
        'form': form, 'sent': sent, 'limited': limited, 'explore_tabs': _explore_tabs(),
    }, status=status)

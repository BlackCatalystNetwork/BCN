"""Loads BCN's employer list (directory/data/employers.json.gz) into the directory.

Safe to run again: new employers are added, changed ones updated, and ones no longer in the
file are marked "dropped" (hidden). Suggested companies and anything Banks set to "Not listed"
are never touched.
"""
import gzip
import json
from pathlib import Path

from django.db import transaction

from .models import AREA_LABELS, BLOCKED_NAMES, PROVINCES, UNCHECKED_INDUSTRY, DirectoryEmployer, _wrap, norm_name

DATA_FILE = Path(__file__).resolve().parent / 'data' / 'employers.json.gz'
FIELDS = ['name', 'norm_name', 'kind', 'sector', 'industry', 'location', 'provinces', 'description',
          'work_sites', 'areas', 'careers_url', 'openings', 'remote_openings', 'size', 'remote', 'cpg',
          'open_data']
_CODES = dict(PROVINCES)


def _row(e):
    """One entry of the list file (short keys from the preview page) as model fields."""
    url = (e.get('u') or '').strip()
    sector, industry = e.get('sec') or '', e.get('i') or ''
    description, tags = e.get('d') or '', list(e.get('t') or [])
    # Guard against the old placeholder returning in a future list file: entries filed as
    # miscellaneous wholesalers only because their industry was unknown/guessed/not checked
    # are labelled honestly and lose the sales/logistics tags that followed the placeholder.
    # (City-licence wholesalers keep their real wholesale label.)
    if industry == 'Miscellaneous merchant wholesalers' and 'City business licence' not in description:
        sector = industry = UNCHECKED_INDUSTRY
        tags = [t for t in tags if t not in ('sales', 'logi')]
        description = description.replace(
            ' Industry not known; listed under wholesale for now.', ' Industry not yet checked.')
        description = description.replace(
            'Industry guessed from the company name.', 'Industry not yet checked.')
    return {
        'name': e['n'].strip()[:200],
        'norm_name': norm_name(e['n']),
        'kind': e.get('g') if e.get('g') in ('P', 'A', 'G') else 'P',
        'sector': sector[:120],
        'industry': industry[:120],
        'location': (e.get('l') or '')[:120],
        'provinces': _wrap(p for p in e.get('p') or [] if p in _CODES),
        'description': description[:300],
        'work_sites': (e.get('w') or '')[:200],
        'areas': _wrap(t for t in tags if t in AREA_LABELS),
        'careers_url': url[:500] if url.startswith(('https://', 'http://')) else '',
        'openings': max(int(e.get('o') or 0), 0),
        'remote_openings': max(int(e.get('r') or 0), 0),
        'size': e.get('z') if e.get('z') in ('S', 'M', 'U') else '',
        'remote': bool(e.get('rem')),
        'cpg': bool(e.get('cpg')),
        'open_data': e.get('s') == 'ogl',
    }


def load(path=DATA_FILE):
    with gzip.open(path, 'rt', encoding='utf-8') if str(path).endswith('.gz') else open(path, encoding='utf-8') as f:
        return json.load(f)


@transaction.atomic
def import_list(entries):
    wanted, skipped = {}, 0
    for e in entries:
        if not e.get('n') or BLOCKED_NAMES.search(e['n']):
            skipped += 1
            continue
        row = _row(e)
        key = f"list:{row['norm_name']}|{row['location'].lower()}"[:300]
        if key in wanted:
            skipped += 1
            continue
        wanted[key] = row

    existing = {o.key: o for o in DirectoryEmployer.objects.filter(origin='list')}
    new, changed, dropped = [], [], []
    for key, row in wanted.items():
        obj = existing.get(key)
        if obj is None:
            new.append(DirectoryEmployer(key=key, origin='list', status='listed', **row))
            continue
        dirty = any(getattr(obj, f) != v for f, v in row.items())
        if obj.status == 'dropped':  # back in the file
            obj.status, dirty = 'listed', True
        if dirty:
            for f, v in row.items():
                setattr(obj, f, v)
            changed.append(obj)
    for key, obj in existing.items():
        if key not in wanted and obj.status == 'listed':
            obj.status = 'dropped'
            dropped.append(obj)

    DirectoryEmployer.objects.bulk_create(new, batch_size=1000)
    DirectoryEmployer.objects.bulk_update(changed, FIELDS + ['status'], batch_size=1000)
    DirectoryEmployer.objects.bulk_update(dropped, ['status'], batch_size=1000)
    return {'added': len(new), 'updated': len(changed), 'dropped': len(dropped), 'skipped': skipped}

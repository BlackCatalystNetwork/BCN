"""Hiring across Canada: the employer directory (Banks, 2026-11-17).

Two kinds of rows share one table:
- origin "list": BCN's own list (directory/data/employers.json.gz, from the "BCN Employer Directory"
  preview), loaded by `manage.py import_directory`. Listed straight away.
- origin "suggested": companies visitors suggest on /careers/hiring-across-canada/suggest/. They wait as
  "pending" and never show on the page until Banks checks them and lists them in the admin.
"""
import re

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

PROVINCES = [
    ('AB', 'Alberta'), ('BC', 'British Columbia'), ('MB', 'Manitoba'), ('NB', 'New Brunswick'),
    ('NL', 'Newfoundland and Labrador'), ('NS', 'Nova Scotia'), ('NT', 'Northwest Territories'),
    ('NU', 'Nunavut'), ('ON', 'Ontario'), ('PE', 'Prince Edward Island'), ('QC', 'Quebec'),
    ('SK', 'Saskatchewan'), ('YT', 'Yukon'),
]
NORTH = ('YT', 'NT', 'NU')

# Kinds of work, in the order the filter shows them (same keys as the preview page)
AREAS = [
    ('cust', 'Customer service'), ('admin', 'Admin & office'), ('sales', 'Sales & retail'),
    ('fin', 'Accounting, banking & finance'), ('tech', 'Tech & IT'), ('health', 'Health care'),
    ('trades', 'Skilled trades'), ('logi', 'Warehouse, logistics & driving'),
    ('prod', 'Manufacturing & production'), ('hosp', 'Hotels, food & events'), ('eng', 'Engineering'),
    ('sci', 'Science & lab'), ('edu', 'Education'), ('legal', 'Legal & paralegal'),
    ('gov', 'Government & public service'), ('comm', 'Community & non-profit'),
    ('avi', 'Aviation & airports'), ('mine', 'Mining & energy'), ('farm', 'Farming & food production'),
    ('comp', 'Compliance & risk'), ('aml', 'AML, KYC & fraud'),
]
AREA_LABELS = dict(AREAS)

# Honest label for list entries whose industry BCN has not checked yet (Dec 23, 2026 audit:
# 17,166 public-record entries were filed as "Miscellaneous merchant wholesalers" only because
# their industry was unknown). Shown as its own industry filter, sorted last.
UNCHECKED_INDUSTRY = 'Industry not yet checked'

# Never listed, whatever the list file or a visitor says (CLAUDE.md: never contact or mention it).
# Job boards and aggregators are also kept out: this directory lists employers, and a board's
# listings are other employers' jobs (Banks, 2026-12-23, on Talent.com). Patterns are anchored
# to the exact brands so unrelated names (e.g. "Indeed Alberta Corp.") and staffing agencies,
# which do place workers with employers, are not caught.
BLOCKED_NAMES = re.compile(
    r'western\s*financial|westernfg|western\s*fg\b'
    r'|^(?:talent\.com|matcha\.fm|glassdoor|ziprecruiter|workopolis|careerbuilder|'
    r'simply\s*hired|jooble|adzuna|jora|neuvoo|careerjet|jobrapido|jobboom|eluta|wowjobs|'
    r'careerowl|workbc|saskjobs|jobs\.ca)\b'
    r'|^indeed(?:\s+(?:canada|inc|corp|corporation))*\s*\.?$'
    r'|^linkedin(?:\s+(?:canada|inc|corp|corporation))*\s*\.?$'
    r'|^monster\s+(?:canada|worldwide)\b'
    r'|^job\s*bank(?:\s+canada)?\s*\.?$',
    re.I)

_SUFFIXES = re.compile(r'\b(inc|incorporated|ltd|limited|ltee|corp|corporation|co|company|llc|lp|ulc)\b')


def norm_name(name):
    """'ACME Farms Ltd.' and 'Acme Farms' give the same key, so duplicates are caught."""
    s = re.sub(r'[^a-z0-9 ]+', ' ', (name or '').lower().replace('&', ' and '))
    s = _SUFFIXES.sub(' ', s)
    return ' '.join(s.split())[:200]


def _wrap(codes):
    """Stored as ',AB,ON,' so a filter can match ',AB,' without matching another code."""
    codes = [c for c in codes if c]
    return ',' + ','.join(codes) + ',' if codes else ''


class DirectoryEmployer(models.Model):
    KIND_CHOICES = [('P', 'Private company'), ('A', 'Crown corporation or non-profit'), ('G', 'Government')]
    SIZE_CHOICES = [('', 'Not known'), ('S', 'Small team'), ('M', 'Mid-sized'), ('U', 'Local employer')]
    STATUS_CHOICES = [
        ('pending', 'Suggested, not checked yet'),
        ('listed', 'On the page'),
        ('rejected', 'Not listed'),
        ('dropped', 'Dropped from the BCN list file'),
    ]
    ORIGIN_CHOICES = [('list', 'BCN list'), ('suggested', 'Suggested by a visitor')]

    key = models.CharField(max_length=300, unique=True, editable=False)
    name = models.CharField(max_length=200)
    norm_name = models.CharField(max_length=200, db_index=True, editable=False)
    kind = models.CharField(max_length=1, choices=KIND_CHOICES, default='P')
    sector = models.CharField(max_length=120, blank=True, help_text='Industry group, e.g. Finance and insurance')
    industry = models.CharField(max_length=120, blank=True, help_text='Shown on the card, e.g. Credit unions')
    location = models.CharField(max_length=120, blank=True, help_text='City and province, e.g. Red Deer, AB')
    provinces = models.CharField(max_length=60, blank=True, help_text='Province codes, e.g. ,AB,ON,')
    description = models.CharField(max_length=300, blank=True, help_text='Shown on the card. Facts only.')
    work_sites = models.CharField(max_length=200, blank=True, help_text='Rural or northern work sites, if any')
    areas = models.CharField(max_length=200, blank=True, help_text='Kinds of work, e.g. ,admin,fin,')
    careers_url = models.URLField(max_length=500, blank=True, help_text="The employer's own careers page")
    openings = models.PositiveIntegerField(default=0, help_text='Openings seen in recent job alerts')
    remote_openings = models.PositiveIntegerField(default=0)
    size = models.CharField(max_length=1, choices=SIZE_CHOICES, blank=True)
    remote = models.BooleanField(default=False, help_text='Has remote roles in Canada')
    cpg = models.BooleanField(default=False, help_text='Consumer packaged goods')
    open_data = models.BooleanField(default=False, help_text='From Government of Canada open data (licence line shows on the card)')

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', db_index=True)
    origin = models.CharField(max_length=10, choices=ORIGIN_CHOICES, default='suggested')
    times_suggested = models.PositiveIntegerField(default=0, help_text='How many times visitors suggested it')
    suggested_at = models.DateTimeField(null=True, blank=True)
    suggested_website = models.URLField(max_length=500, blank=True, help_text='The website the visitor gave. Check it before listing.')
    suggestion_note = models.TextField(blank=True, help_text="The visitor's note. Never shown on the page.")
    review_notes = models.TextField(blank=True, help_text='Log the check before listing a suggestion: real company website, where else it appears, red flags looked for')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'directory employer'

    def __str__(self):
        return f'{self.name} ({self.get_status_display()})'

    @property
    def province_codes(self):
        return [c for c in self.provinces.split(',') if c]

    @property
    def area_codes(self):
        return [c for c in self.areas.split(',') if c]

    @property
    def area_labels(self):
        return [AREA_LABELS[c] for c in self.area_codes if c in AREA_LABELS]

    @property
    def place(self):
        if self.location:
            return self.location
        names = dict(PROVINCES)
        return ', '.join(names.get(c, c) for c in self.province_codes) or 'Canada'

    def clean(self):
        if self.status == 'listed' and BLOCKED_NAMES.search(self.name):
            raise ValidationError({'status': 'This employer is never listed.'})
        if self.status == 'listed' and self.origin == 'suggested' and not self.review_notes.strip():
            raise ValidationError({'review_notes': 'Log the check before listing a suggested company.'})
        if self.careers_url and not self.careers_url.startswith(('https://', 'http://')):
            raise ValidationError({'careers_url': 'Use a web address that starts with https://'})

    def save(self, *args, **kwargs):
        self.norm_name = norm_name(self.name)
        if not self.key:
            self.key = f'{self.origin}:{self.norm_name}|{self.provinces or self.location.lower()}'[:300]
        if self.status in ('listed', 'rejected') and self.origin == 'suggested' and not self.reviewed_at:
            self.reviewed_at = timezone.now()
        super().save(*args, **kwargs)


class CompanySuggestion(DirectoryEmployer):
    """The review queue: suggested companies waiting for Banks (admin only)."""
    class Meta:
        proxy = True
        verbose_name = 'company suggestion'
        verbose_name_plural = 'company suggestions (waiting for you)'

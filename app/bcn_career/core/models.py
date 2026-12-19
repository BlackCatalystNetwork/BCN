import uuid
from datetime import timedelta

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils import timezone
from django.contrib.auth.models import User

# Upper bound for SkillProfile.years_experience; resume.html's max= must match
MAX_YEARS_EXPERIENCE = 60


JOURNEY_CHOICES = [
    ('pre_arrival', 'Pre-arrival'),
    ('just_arrived', 'Just arrived (under 6 months)'),
    ('been_here', 'Been here a while (1+ years)'),
]

SECTOR_CHOICES = [
    ('finance', 'Finance & Banking / AML'),
    ('technology', 'Technology'),
    ('customer_success', 'Customer Success'),
    ('ux_ui', 'UX/UI Design'),
    ('human_resources', 'Human Resources'),
    ('marketing', 'Marketing & Communications'),
    ('engineering', 'Engineering'),
    ('education', 'Education'),
    ('legal', 'Legal'),
    ('supply_chain', 'Supply Chain & Logistics'),
    ('insurance_accounting', 'Insurance & Accounting'),
    ('product_marketing', 'Product Marketing & Management'),
    ('public_sector', 'Government & Public Sector'),
    ('ai', 'AI & Machine Learning'),
    ('health_community', 'Health, Care & Community'),
    ('transport_manufacturing', 'Transport, Warehousing & Manufacturing'),
    ('retail_hospitality', 'Retail, Hospitality, Sales & Own Business'),
    ('science_agriculture', 'Science, Environment & Agriculture'),
    ('creative_language', 'Creative, Language & Media'),
    ('risk_privacy', 'Risk & Privacy'),
]

SECTOR_STATUS = {
    'finance': 'complete',
    'technology': 'complete',
    'customer_success': 'complete',
    'ux_ui': 'complete',
    'human_resources': 'complete',
    'marketing': 'complete',
    'engineering': 'complete',
    'education': 'complete',
    'legal': 'complete',
    'supply_chain': 'complete',
    'insurance_accounting': 'complete',
    'product_marketing': 'complete',
    'public_sector': 'complete',
    'ai': 'complete',
    'health_community': 'complete',
    'transport_manufacturing': 'complete',
    'retail_hospitality': 'complete',
    'science_agriculture': 'complete',
    'creative_language': 'complete',
    'risk_privacy': 'complete',
}


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    journey_stage = models.CharField(max_length=20, choices=JOURNEY_CHOICES, blank=True)
    target_sectors = models.JSONField(default=list, blank=True)
    show_in_directory = models.BooleanField(default=False, help_text="Opt in to appear in the community network directory")
    professional_headline = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    linkedin_url = models.CharField(max_length=300, blank=True)
    open_to_referrals = models.BooleanField(default=False, help_text="Open to peer referrals / introductions")
    # Set when the member clicks the link in their confirmation email (core/email_confirm.py)
    email_confirmed_at = models.DateTimeField(null=True, blank=True)
    # Resume uploads allowed for this member, ever (Banks, 2026-10-24). Raise it in Admin on request.
    resume_upload_limit = models.PositiveSmallIntegerField(
        default=2, help_text="How many resumes this member may upload in total. Raise it to allow more.")
    # One "share your experience" email after results (core/feedback.py); off if they ask
    experience_email_sent_at = models.DateTimeField(null=True, blank=True)
    feedback_emails_off = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"


class MemberConnection(models.Model):
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('accepted', 'Accepted'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_sent')
    target = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_received')
    message = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('requester', 'target')

    def __str__(self):
        return f"{self.requester.username} → {self.target.username} ({self.status})"


class JobTitle(models.Model):
    TIER_CHOICES = [(1, 'Tier 1'), (2, 'Tier 2'), (3, 'Tier 3')]

    id = models.CharField(max_length=50, primary_key=True)
    sector = models.CharField(max_length=30, choices=SECTOR_CHOICES)
    title = models.CharField(max_length=200)
    tier = models.IntegerField(choices=TIER_CHOICES)
    core_skills = models.JSONField(default=list)
    supporting_skills = models.JSONField(default=list)
    missing_certifications = models.JSONField(default=list)
    terminology_gap = models.TextField(blank=True)
    recommended_actions = models.JSONField(default=list)
    max_score_without_cert = models.IntegerField(default=70)
    newcomer_typically_has = models.JSONField(default=list, blank=True)
    newcomer_typically_missing = models.JSONField(default=list, blank=True)
    special_warning = models.TextField(blank=True)
    summary = models.TextField(blank=True, help_text='One plain sentence: what this job is. Shown under the title on results.')
    day_to_day = models.JSONField(default=list, blank=True, help_text='Up to 3 short points: a typical day in this role.')

    class Meta:
        verbose_name_plural = "Job titles"
        ordering = ['sector', 'title']

    def __str__(self):
        return f"{self.title} ({self.get_sector_display()})"


def resume_path(instance, filename):
    """Random file name, so a resume's location can't be guessed from the member's name."""
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return f"resumes/{uuid.uuid4().hex}{'.' + ext if ext in ('pdf', 'docx') else ''}"


class SkillProfile(models.Model):
    SOURCE_CHOICES = [
        ('resume_upload', 'Resume Upload'),
        ('manual_entry', 'Manual Entry'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skill_profiles')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    resume_file = models.FileField(upload_to=resume_path, blank=True, null=True)
    extracted_skills = models.JSONField(default=list)
    years_experience = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(MAX_YEARS_EXPERIENCE)])
    highest_credential = models.CharField(max_length=200, blank=True)
    current_title = models.CharField(max_length=200, blank=True)
    target_title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile for {self.user.username} ({self.source})"


@receiver(post_delete, sender=SkillProfile)
def _remove_resume_file(sender, instance, **kwargs):
    """A resume leaves the disk with its row, however the row goes (admin, cascade from a deleted
    user, a script), not only through delete_member and the 6-month purge (live audit, 2026-12-08)."""
    if instance.resume_file:
        instance.resume_file.delete(save=False)


class GapReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gap_reports')
    skill_profile = models.ForeignKey(SkillProfile, on_delete=models.CASCADE)
    results = models.JSONField(default=list)
    # Which matcher produced these results ('' = before versioning, 2026-10-21)
    matcher_version = models.CharField(max_length=20, blank=True)
    rescored_at = models.DateTimeField(null=True, blank=True,
                                       help_text="When a matcher fix changed this member's saved scores")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Gap report for {self.user.username} ({self.created_at:%Y-%m-%d})"


SHARE_LINK_DAYS = 30  # a public results link stops working after this


class ShareTokenQuerySet(models.QuerySet):
    def live(self):
        """Turned on and younger than SHARE_LINK_DAYS."""
        cutoff = timezone.now() - timedelta(days=SHARE_LINK_DAYS)
        return self.filter(is_active=True, created_at__gte=cutoff)


class ShareToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    gap_report = models.ForeignKey(GapReport, on_delete=models.CASCADE)
    token = models.CharField(max_length=64, unique=True)
    is_active = models.BooleanField(default=True)
    view_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ShareTokenQuerySet.as_manager()

    def __str__(self):
        return f"Share: {self.user.username} ({self.token})"


class KitFailure(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    email = models.EmailField()
    event_type = models.CharField(max_length=50)
    sector = models.CharField(max_length=30, blank=True)
    journey_stage = models.CharField(max_length=20, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class OutcomeTracking(models.Model):
    STATUS_CHOICES = [
        ('landed', 'Landed a role'),
        ('still_looking', 'Still looking'),
        ('making_progress', 'Making progress'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, blank=True)
    role_landed = models.CharField(max_length=200, blank=True)
    company_type = models.CharField(max_length=200, blank=True)
    how_bcn_helped = models.TextField(blank=True)
    testimonial_consent = models.BooleanField(default=False)
    responded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Kept after account deletion (tax records) but unlinked from the person
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    stripe_session_id = models.CharField(max_length=200, blank=True)
    amount_cad = models.IntegerField(default=20000)  # cents
    currency = models.CharField(max_length=3, default='cad')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)


# Free-mail and ISP domains never count as a company email domain, and these
# hosts are listings or social pages, not a company's own website
FREE_MAIL_DOMAINS = {
    'gmail.com', 'googlemail.com', 'yahoo.com', 'yahoo.ca', 'ymail.com', 'hotmail.com',
    'hotmail.ca', 'outlook.com', 'live.com', 'live.ca', 'msn.com', 'icloud.com', 'me.com',
    'mac.com', 'aol.com', 'protonmail.com', 'proton.me', 'gmx.com', 'gmx.net', 'mail.com',
    'yandex.com', 'zoho.com', 'zohomail.com', 'shaw.ca', 'telus.net', 'rogers.com',
    'sympatico.ca', 'bell.net', 'eastlink.ca', 'sasktel.net',
}
NOT_COMPANY_SITES = {
    'facebook.com', 'instagram.com', 'linkedin.com', 'x.com', 'twitter.com', 'tiktok.com',
    'google.com', 'sites.google.com', 'business.site', 'wixsite.com', 'jobbank.gc.ca',
    'indeed.com', 'ca.indeed.com', 'kijiji.ca', 'craigslist.org', 'glassdoor.com', 'glassdoor.ca',
}

# Banks, 2026-10-21: re-check every verified employer every 6 months
VERIFICATION_VALID_DAYS = 183


def clean_domain(value):
    """'info@Acme.ca', '@acme.ca' and 'https://www.acme.ca/jobs' all give 'acme.ca'."""
    from urllib.parse import urlsplit
    value = (value or '').strip().lower()
    if '://' in value:
        value = urlsplit(value).hostname or ''
    value = value.rsplit('@', 1)[-1].strip('/. ')
    return value[4:] if value.startswith('www.') else value


def _same_or_subdomain(a, b):
    return a == b or a.endswith('.' + b) or b.endswith('.' + a)


def _is_listed(domain, listed):
    return any(domain == d or domain.endswith('.' + d) for d in listed)


def email_domain_problem(website, email_domain):
    """Why this employer's email domain can't confirm it, or None if it can.
    The domain must belong to the company's own website and not be free mail."""
    domain, site = clean_domain(email_domain), clean_domain(website)
    if not domain or '.' not in domain:
        return 'Enter the domain of an email address published on the company website, such as acme.ca.'
    if _is_listed(domain, FREE_MAIL_DOMAINS):
        return 'A free-mail address (Gmail, Yahoo, Hotmail and so on) does not confirm an employer.'
    if not site or _is_listed(site, NOT_COMPANY_SITES):
        return "The website must be the company's own site, not a social page or job board."
    if not _same_or_subdomain(domain, site):
        return f'The email domain {domain} does not match the website {site}.'
    return None


class VerifiedEmployer(models.Model):
    """Employers BCN has checked. Job Bank postings are shown only from these
    (Banks, 2026-10-10: about half of Job Bank postings are fake). Verification
    needs a confirmed company email domain and lapses after 6 months (2026-10-21)."""
    STATUS_CHOICES = [
        ('pending', 'Not checked yet'),
        ('verified', 'Verified by BCN'),
        ('suspect', 'SUSPECT - do not show'),
    ]

    name = models.CharField(max_length=200, unique=True, help_text="Employer name as it appears on Job Bank")
    website = models.URLField(help_text="The company's own website")
    email_domain = models.CharField(max_length=253, blank=True, help_text="Domain of a company email address published on its own website, e.g. acme.ca from info@acme.ca. Must match the website. Gmail, Yahoo and other free mail never count.")
    directory_url = models.URLField(blank=True, help_text="Where the company or role also appears (Chamber, AAA, industry association)")
    # New employers start unchecked, so adding one never shows its postings by itself
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, help_text="Log the check: website, where the company email was published, directory, red flags looked for (posting repeated for years, Gmail/Yahoo-only contact, no web presence beyond job postings)")
    verified_at = models.DateField(null=True, blank=True, help_text="Date of the last check that marked this employer verified. Postings stop showing 6 months after it until someone re-checks.")
    # The "to check" queue: unverified employers behind fresh Job Bank postings are
    # recorded automatically (core/jobbank.py), and website-checked outreach leads
    # are imported into the same queue, so Banks checks only the ones that matter.
    times_seen = models.PositiveIntegerField(default=0, help_text="On how many days this employer has appeared in members' Job Bank results. 0 for employers imported from the outreach leads.")
    last_seen = models.DateField(null=True, blank=True, help_text="The last day a fresh posting from this employer appeared in a member's Job Bank results")
    example_posting_url = models.URLField(max_length=500, blank=True, help_text="One example Job Bank posting from this employer, so the check can start from a real posting")

    class Meta:
        ordering = ['name']

    @property
    def verification_expires(self):
        from datetime import timedelta
        return self.verified_at + timedelta(days=VERIFICATION_VALID_DAYS) if self.verified_at else None

    def is_currently_verified(self, today=None):
        """Verified, with a logged check, a confirmed email domain and a check under 6 months old.
        Checked again here because a bulk update skips clean()."""
        from django.utils import timezone
        today = today or timezone.localdate()
        return (self.status == 'verified' and bool(self.notes.strip()) and self.verified_at is not None
                and today < self.verification_expires
                and email_domain_problem(self.website, self.email_domain) is None)

    def clean(self):
        from django.core.exceptions import ValidationError
        self.email_domain = clean_domain(self.email_domain)
        if self.status != 'verified':
            return
        errors = {}
        if not self.notes.strip():
            errors['notes'] = 'Log the check before marking an employer verified.'
        problem = email_domain_problem(self.website, self.email_domain)
        if problem:
            errors['email_domain'] = problem
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.email_domain = clean_domain(self.email_domain)
        if self.status == 'verified' and not self.verified_at:
            from django.utils import timezone
            self.verified_at = timezone.localdate()
        elif self.status != 'verified':
            self.verified_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


NEWSLETTER_CONSENT_TEXT = ("Yes, send me the BCN newsletter with career tips, events and "
                           "opportunities. I can unsubscribe at any time.")


class NewsletterSubscriber(models.Model):
    """CASL consent record for the BCN newsletter. BCN has no newsletter tool yet,
    so the list lives here and is exported to CSV from admin (Banks, 2026-10-21)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='newsletter')
    email = models.EmailField(help_text="Email the member agreed with")
    consented_at = models.DateTimeField()
    consent_text = models.TextField(help_text="The exact checkbox wording the member ticked")
    source = models.CharField(max_length=100, help_text="Where the member agreed")
    unsubscribed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-consented_at']

    @property
    def is_subscribed(self):
        return self.unsubscribed_at is None

    def __str__(self):
        return f"{self.email} ({'subscribed' if self.is_subscribed else 'unsubscribed'})"


class PageViewDaily(models.Model):
    """First-party page-view counts (Banks, 2026-12-10): one row per page per day.

    This is the app's own analytics, so members are never tracked by a third
    party. Privacy is by construction: the only things stored are the path, the
    date and the count. No IP addresses, user IDs, user agents or query strings
    (a query string can carry a token, so it is stripped before counting).
    Banks reads the totals in admin to see which pages members actually open —
    in particular the two employer pages, for the merge decision.
    """
    path = models.CharField(max_length=500, help_text="Page path, without any query string")
    date = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-date', '-count', 'path']
        verbose_name = 'page view (daily)'
        verbose_name_plural = 'page views (daily)'
        constraints = [
            models.UniqueConstraint(fields=['path', 'date'], name='unique_page_view_per_day'),
        ]

    def __str__(self):
        return f"{self.path} — {self.date}: {self.count}"


class VisitSourceDaily(models.Model):
    """Where visitors arrive from, as counts only (SEO sprint, Banks 2026-12-14): one row per page, day and
    kind of source (a search engine, BCN's website, social media, an AI assistant or another site).

    Same privacy rule as PageViewDaily: only the page path, the date, the kind of source and a count are
    stored. The referring address itself is never kept, and neither is anything about the visitor.
    """
    SOURCES = [
        ('search', 'Search engine'),
        ('bcn_website', 'BCN website'),
        ('social', 'Social media'),
        ('ai', 'AI assistant'),
        ('other', 'Another site'),
    ]
    path = models.CharField(max_length=500, help_text="Page the visitor arrived on, without any query string")
    date = models.DateField()
    source = models.CharField(max_length=20, choices=SOURCES)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-date', '-count', 'path']
        verbose_name = 'visit source (daily)'
        verbose_name_plural = 'visit sources (daily)'
        constraints = [
            models.UniqueConstraint(fields=['path', 'date', 'source'], name='unique_visit_source_per_day'),
        ]

    def __str__(self):
        return f"{self.path} — {self.date} — {self.source}: {self.count}"


class ToolUseDaily(models.Model):
    """How often the free tools are actually used, as counts only (SEO remediation, Banks 2026-12-14):
    resume checks completed and resume template downloads, one row per event, file and day.

    Same privacy rule as PageViewDaily: only the event, which template file, the date and a count are
    stored. Nothing about the visitor, and never anything from their resume.
    """
    EVENTS = [
        ('resume_check', 'Resume checks completed'),
        ('template_download', 'Resume template downloads'),
    ]
    event = models.CharField(max_length=30, choices=EVENTS)
    detail = models.CharField(max_length=80, blank=True,
                              help_text="Which template file, for downloads; blank for resume checks")
    date = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-date', 'event', 'detail']
        verbose_name = 'tool use (daily)'
        verbose_name_plural = 'tool use (daily)'
        constraints = [
            models.UniqueConstraint(fields=['event', 'detail', 'date'], name='unique_tool_use_per_day'),
        ]

    def __str__(self):
        return f"{self.event} {self.detail} — {self.date}: {self.count}"

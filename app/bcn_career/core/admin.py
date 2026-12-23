import csv
from datetime import timedelta

from django.contrib import admin, messages
from django.db import models
from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from .csv_safe import safe_row
from .models import (
    VERIFICATION_VALID_DAYS, Profile, JobTitle, SkillProfile, GapReport,
    ShareToken, KitFailure, OutcomeTracking, Transaction,
    MemberConnection, VerifiedEmployer, NewsletterSubscriber, PageViewDaily, VisitSourceDaily,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'country', 'journey_stage', 'show_in_directory', 'open_to_referrals',
                    'email_confirmed_at', 'resume_upload_limit', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'city', 'professional_headline']
    list_filter = ['journey_stage', 'country', 'show_in_directory', 'open_to_referrals',
                   ('email_confirmed_at', admin.EmptyFieldListFilter)]
    actions = ['resend_confirmation', 'confirm_email']

    @admin.action(description='Send a new confirmation link (unconfirmed members only)')
    def resend_confirmation(self, request, queryset):
        from collections import Counter
        from .email_confirm import send_confirmation
        results = Counter(send_confirmation(p.user)
                          for p in queryset.filter(email_confirmed_at__isnull=True).select_related('user'))
        messages.info(request, f"Sent {results['sent']}. Failed {results['failed']} (check ZeptoMail). "
                               f"Held back {results['limited']} (sent recently, or this hour's cap is reached).")

    @admin.action(description='Confirm email (member asked for help and owns the address)')
    def confirm_email(self, request, queryset):
        from django.utils import timezone
        done = queryset.filter(email_confirmed_at__isnull=True).update(email_confirmed_at=timezone.now())
        messages.success(request, f'Confirmed {done} member(s). They can sign in and use the app now.')


@admin.register(JobTitle)
class JobTitleAdmin(admin.ModelAdmin):
    list_display = ['title', 'sector', 'tier', 'max_score_without_cert']
    list_filter = ['sector', 'tier']
    search_fields = ['title']
    list_editable = ['tier', 'max_score_without_cert']


@admin.register(SkillProfile)
class SkillProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'source', 'current_title', 'target_title', 'created_at']
    list_filter = ['source']
    search_fields = ['user__username', 'current_title', 'target_title']


@admin.register(GapReport)
class GapReportAdmin(admin.ModelAdmin):
    list_display = ['user', 'matcher_version', 'rescored_at', 'created_at']
    list_filter = ['matcher_version']
    search_fields = ['user__username']


@admin.register(ShareToken)
class ShareTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'is_active', 'view_count', 'created_at']
    list_filter = ['is_active']
    search_fields = ['token', 'user__username']


@admin.register(KitFailure)
class KitFailureAdmin(admin.ModelAdmin):
    list_display = ['email', 'event_type', 'created_at']
    list_filter = ['event_type']


@admin.register(OutcomeTracking)
class OutcomeTrackingAdmin(admin.ModelAdmin):
    list_display = ['user', 'status', 'role_landed', 'responded_at']
    list_filter = ['status']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount_cad', 'status', 'created_at']
    list_filter = ['status']


@admin.register(MemberConnection)
class MemberConnectionAdmin(admin.ModelAdmin):
    list_display = ['requester', 'target', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['requester__username', 'target__username', 'message']


class VerificationStateFilter(admin.SimpleListFilter):
    title = 'verification'
    parameter_name = 'verification'

    def lookups(self, request, model_admin):
        return [('current', 'Current (shown on the site)'), ('expired', 'Due for re-check (hidden)'),
                ('incomplete', 'Verified but missing email domain or notes (hidden)')]

    def queryset(self, request, queryset):
        from datetime import timedelta
        from django.db.models import Q
        from django.utils import timezone
        cutoff = timezone.localdate() - timedelta(days=VERIFICATION_VALID_DAYS)
        verified = queryset.filter(status='verified')
        incomplete = Q(email_domain='') | Q(notes='')
        if self.value() == 'current':
            return verified.filter(verified_at__gt=cutoff).exclude(incomplete)
        if self.value() == 'expired':
            return verified.filter(verified_at__lte=cutoff)
        if self.value() == 'incomplete':
            return verified.filter(incomplete)
        return queryset


@admin.action(description='Re-checked today: renew verification for 6 months')
def mark_rechecked(modeladmin, request, queryset):
    """Only renews rows that still pass the check (logged notes, confirmed email domain)."""
    from django.core.exceptions import ValidationError
    from django.utils import timezone
    renewed, refused = 0, []
    for e in queryset.filter(status='verified'):
        try:
            e.full_clean()
        except ValidationError:
            refused.append(e.name)
            continue
        e.verified_at = timezone.localdate()
        e.save()
        renewed += 1
    modeladmin.message_user(request, f'Renewed {renewed} employer(s) for 6 months.')
    if refused:
        modeladmin.message_user(request, 'Not renewed, fix the email domain or notes first: ' + ', '.join(refused),
                                level=messages.WARNING)


@admin.register(VerifiedEmployer)
class VerifiedEmployerAdmin(admin.ModelAdmin):
    # The "to check" queue comes first in practice: employers members keep
    # hitting (times_seen, most first) are the ones worth Banks's time.
    list_display = ['name', 'status', 'times_seen', 'last_seen', 'website', 'email_domain', 'verified_at', 'expires']
    ordering = ['-times_seen', '-last_seen', 'name']
    list_filter = ['status', VerificationStateFilter, 'verified_at']
    search_fields = ['name', 'website', 'email_domain', 'notes']
    actions = [mark_rechecked]
    formfield_overrides = {models.URLField: {'assume_scheme': 'https'}}

    @admin.display(description='Re-check by')
    def expires(self, obj):
        return obj.verification_expires


@admin.action(description='Export selected to CSV (with consent records)')
def export_newsletter_csv(modeladmin, request, queryset):
    resp = HttpResponse(content_type='text/csv')
    resp['Content-Disposition'] = 'attachment; filename=newsletter_subscribers.csv'
    w = csv.writer(resp)
    w.writerow(['email', 'first_name', 'consented_at', 'consent_text', 'source',
                'unsubscribed', 'unsubscribed_at'])
    for s in queryset.select_related('user'):
        w.writerow(safe_row([s.email, s.user.first_name, s.consented_at.isoformat(), s.consent_text,
                    s.source, 'yes' if s.unsubscribed_at else 'no',
                    s.unsubscribed_at.isoformat() if s.unsubscribed_at else '']))
    return resp


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    """Consent records are proof under CASL, so nobody edits them by hand."""
    list_display = ['email', 'first_name', 'consented_at', 'source', 'unsubscribed_at']
    list_filter = ['source', ('unsubscribed_at', admin.EmptyFieldListFilter)]
    search_fields = ['email', 'user__first_name']
    actions = [export_newsletter_csv]

    @admin.display(description='First name')
    def first_name(self, obj):
        return obj.user.first_name

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VisitSourceDaily)
class VisitSourceDailyAdmin(admin.ModelAdmin):
    """Read-only: how many visits came from search, BCN's website, social media or AI assistants, per page and day."""
    list_display = ['path', 'date', 'source', 'count']
    list_filter = ['source', 'date']
    search_fields = ['path']
    date_hierarchy = 'date'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(PageViewDaily)
class PageViewDailyAdmin(admin.ModelAdmin):
    """Read-only counts: what Banks needs is which pages members open, not who opened them.
    The list is daily rows; the totals for the last 30 days sit at the top of the list, so the
    two employer pages can be compared at a glance for the merge decision."""
    list_display = ['path', 'date', 'count']
    list_filter = ['date']
    search_fields = ['path']
    ordering = ['-date', '-count']
    date_hierarchy = 'date'

    def changelist_view(self, request, extra_context=None):
        since = timezone.localdate() - timedelta(days=29)
        totals = (PageViewDaily.objects.filter(date__gte=since)
                  .values('path').annotate(total=Sum('count')).order_by('-total'))
        extra_context = extra_context or {}
        extra_context['page_view_totals_30d'] = totals
        extra_context['page_view_totals_since'] = since
        # Where visitors came from and sign-up to report counts (SEO sprint, Banks 2026-12-14): totals only
        extra_context['source_totals_30d'] = (VisitSourceDaily.objects.filter(date__gte=since)
                                              .values('source').annotate(total=Sum('count')).order_by('-total'))
        extra_context['search_pages_30d'] = (VisitSourceDaily.objects.filter(date__gte=since, source='search')
                                             .values('path').annotate(total=Sum('count')).order_by('-total')[:20])
        extra_context['source_labels'] = dict(VisitSourceDaily.SOURCES)
        from .funnel import funnel
        extra_context['funnel'] = funnel(30)
        return super().changelist_view(request, extra_context=extra_context)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# Members list for Banks (2026-12-23: "can I get the list today to see" older members).
# Admin only (password + 6-digit code); the download stays on her computer, never in a repo.
from django.contrib.auth.admin import UserAdmin as _BaseUserAdmin  # noqa: E402
from django.contrib.auth.models import User  # noqa: E402

from .accounts import last_activity  # noqa: E402


@admin.action(description='Download selected members as a spreadsheet (CSV)')
def export_members_csv(modeladmin, request, queryset):
    resp = HttpResponse(content_type='text/csv')
    resp['Content-Disposition'] = 'attachment; filename=bcn_members.csv'
    w = csv.writer(resp)
    w.writerow(['email', 'first_name', 'last_name', 'signed_up', 'last_signed_in', 'last_active',
                'email_confirmed', 'journey_stage', 'city'])
    for u in queryset.select_related('profile').order_by('date_joined'):
        p = getattr(u, 'profile', None)
        w.writerow(safe_row([u.email, u.first_name, u.last_name, u.date_joined.date().isoformat(),
                             u.last_login.date().isoformat() if u.last_login else '',
                             last_activity(u).date().isoformat(),
                             'yes' if p and p.email_confirmed_at else 'no',
                             p.get_journey_stage_display() if p else '', p.city if p else '']))
    return resp


admin.site.unregister(User)


@admin.register(User)
class MemberAdmin(_BaseUserAdmin):
    list_display = ['email', 'first_name', 'last_name', 'date_joined', 'last_login', 'is_staff']
    list_filter = ['is_staff', 'is_active', 'date_joined', 'last_login']
    ordering = ['date_joined']
    date_hierarchy = 'date_joined'
    actions = [export_members_csv]

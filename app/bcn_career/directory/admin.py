from django.contrib import admin, messages

from .models import BLOCKED_NAMES, CompanySuggestion, DirectoryEmployer

FIELDSETS = [
    ('Suggestion (from the visitor, check before listing)', {
        'fields': ['suggested_website', 'suggestion_note', 'times_suggested', 'suggested_at']}),
    ('Your check', {'fields': ['status', 'review_notes', 'reviewed_at']}),
    ('What the card shows', {'fields': [
        'name', 'kind', 'location', 'provinces', 'industry', 'sector', 'description', 'careers_url', 'areas',
        'work_sites', 'size', 'remote', 'openings', 'remote_openings', 'cpg', 'open_data']}),
]


@admin.action(description='List on the page (needs your check in the notes)')
def list_on_page(modeladmin, request, queryset):
    listed, skipped, no_link = 0, [], []
    for obj in queryset:
        if BLOCKED_NAMES.search(obj.name) or (obj.origin == 'suggested' and not obj.review_notes.strip()):
            skipped.append(obj.name)
            continue
        if not obj.careers_url:
            no_link.append(obj.name)
            continue
        obj.status = 'listed'
        obj.save()
        listed += 1
    if listed:
        modeladmin.message_user(request, f'Listed {listed}.')
    if skipped:
        modeladmin.message_user(request, 'Not listed until you log your check in Review notes: ' + ', '.join(skipped[:10]),
                                level=messages.WARNING)
    if no_link:
        modeladmin.message_user(request, 'Not listed until you add their careers page: ' + ', '.join(no_link[:10]),
                                level=messages.WARNING)


@admin.action(description="Don't list")
def dont_list(modeladmin, request, queryset):
    for obj in queryset:
        obj.status = 'rejected'
        obj.save()
    modeladmin.message_user(request, f'Marked {queryset.count()} as not listed.')


@admin.register(DirectoryEmployer)
class DirectoryEmployerAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'status', 'origin', 'openings', 'times_suggested']
    list_filter = ['status', 'origin', 'kind', 'size']
    search_fields = ['name', 'location', 'industry']
    readonly_fields = ['suggested_website', 'suggestion_note', 'times_suggested', 'suggested_at', 'reviewed_at']
    fieldsets = FIELDSETS
    actions = [list_on_page, dont_list]
    show_full_result_count = False


@admin.register(CompanySuggestion)
class CompanySuggestionAdmin(DirectoryEmployerAdmin):
    """Only the suggestions still waiting, most-suggested first."""
    list_display = ['name', 'location', 'suggested_website', 'times_suggested', 'suggested_at']
    list_filter = []
    ordering = ['-times_suggested', '-suggested_at']

    def get_queryset(self, request):
        return super().get_queryset(request).filter(origin='suggested', status='pending')

    def has_add_permission(self, request):
        return False

from django import template

from core.models import SECTOR_CHOICES

register = template.Library()
SECTOR_LABELS = dict(SECTOR_CHOICES)


@register.filter
def sector_label(code):
    """'insurance_accounting' -> 'Insurance & Accounting' (saved reports store the code)."""
    return SECTOR_LABELS.get(code, code)


@register.filter
def role_info(job_id):
    """What a role is, for the match card: {'summary', 'day_to_day'}."""
    from core.role_summaries import info_for
    return info_for(job_id)


@register.filter
def bridges(job_id):
    """Roles to start now while qualifying for a licensed role: [{'id', 'title', 'summary'}]."""
    from core.bridges import bridges_for
    return bridges_for(job_id)


@register.filter
def member_stories(job_id):
    """Member career stories on the website for this role: [{'title', 'url'}] (core/career_paths.py)."""
    from core.career_paths import stories_for_role
    return stories_for_role(job_id)


@register.filter
def us_titles(job_id):
    """What US job boards usually call this role."""
    from core.us_titles import us_titles_for
    return us_titles_for(job_id)

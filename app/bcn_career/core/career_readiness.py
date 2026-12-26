"""Public career preparation resources. No career data is collected by this page."""
from django.conf import settings
from django.shortcuts import render

from .faq import FREE_TOOLS, free_tool_schema

def readiness_view(request):
    return render(request, 'screens/career_readiness.html', {
        'website': settings.WEBSITE_URL.rstrip('/'),
        'tool_schema': free_tool_schema(settings.SITE_URL, request.path, *FREE_TOOLS['career_readiness']),
    })

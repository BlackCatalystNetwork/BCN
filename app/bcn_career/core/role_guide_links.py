"""Published guides relevant to public skills pages, in addition to member career paths."""
from django.conf import settings

from .career_paths import stories_for_role

# Explicit mappings avoid suggesting unrelated careers. Paths are published website guides.
ADDITIONAL_GUIDES = {
    'clinical_research_coordinator': [
        ('Getting into clinical research in Canada', '/resources/how-to-get-into-clinical-research-in-canada/'),
    ],
    'medical_laboratory_technologist': [
        ('From medical laboratory scientist to MLT in Canada', '/resources/nigerian-medical-laboratory-scientist-to-mlt-in-canada/'),
    ],
    'communications_advisor': [
        ('Marketing and communications careers in Canada', '/resources/how-to-get-a-job-in-marketing-communications-in-canada/'),
    ],
    'digital_marketing': [
        ('AI skills for marketers in Canada', '/resources/ai-skills-for-marketers-in-canada/'),
    ],
    'ai_governance_analyst': [
        ('Moving from HR into AI governance', '/resources/hr-to-ai-governance-in-canada/'),
        ('Moving into AI governance in Canada', '/resources/move-into-ai-governance-in-canada/'),
    ],
    'product_manager': [
        ('What product hiring managers want to see', '/resources/what-product-hiring-managers-want-to-see/'),
    ],
}


def guides_for_role(role_id):
    """Use existing member stories and curated guides, without duplicate destinations."""
    base = settings.WEBSITE_URL.rstrip('/')
    guides = stories_for_role(role_id)
    seen = {guide['url'] for guide in guides}
    for title, path in ADDITIONAL_GUIDES.get(role_id, []):
        url = base + path
        if url not in seen:
            guides.append({'title': title, 'url': url})
            seen.add(url)
    return guides

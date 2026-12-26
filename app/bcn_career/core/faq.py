"""Homepage FAQ (AEO/SEO handover, 2026-10-24). The visible questions and the FAQPage schema are both built
from this list, so they always match word for word. No salaries, demand claims or promised outcomes, and no
community figure: the homepage carries none (Banks, 2026-10-22)."""
import json

from django.conf import settings
from django.utils.safestring import mark_safe

LANDING_FAQ = [
    ('What is the BCN Career App, and who is it for?',
     'The BCN Career App is a free tool from Black Catalyst Network, a community of Black professionals across '
     'Canada. It is built by a newcomer, for newcomers: it shows Black professionals and skilled '
     'newcomers where their experience fits in Canada, instead of leaving them to guess which Canadian job '
     'titles match the work they already know how to do.'),
    ('How does it work?',
     'Upload your resume, or type in your skills. The app matches you to Canadian job titles with a score for '
     'each one, shows the skills you already have, the gaps for each role, and the certifications and next '
     'steps that would help. You can email yourself the report, join the community directory, and opt in to '
     'the Talent Pool.'),
    ('Do I need Canadian experience to use it?',
     'No. The app is built for people whose experience was gained outside Canada. It translates what you have '
     'done into Canadian job titles and the skills those roles ask for, so you can see where you already fit.'),
    ('What does "Canadian experience required" actually mean?',
     'Often it means knowing how things are done here, not a separate skill: different resume formats, interview '
     'expectations, and different names for the same work. The app helps with that translation, showing you '
     'the Canadian title for your experience and what to add next.'),
    ('Can I use it before I move to Canada?',
     'Yes. The app works from anywhere, so you can see which Canadian roles match your experience and what to '
     'work on before you arrive. Choose "Not in Canada yet" when you sign up.'),
    ('Does it cost anything?',
     'No. The BCN Career App is free, and candidates never pay.'),
    ('Do I need an account to use the free tools?',
     'No. The job title lookup, resume check, resume template, skills by role and work while you qualify pages '
     'need no account. Your personal career report needs a free account, so your results can be saved.'),
    ('Which employers hire people based in Canada?',
     'Our international employers page lists companies headquartered outside Canada that hire people based in '
     'Canada: remotely from Canada, in their Canadian offices, or by sponsoring a move abroad. Each listing '
     'says what to check before you apply, such as which countries it hires from, and the page shows when it was last '
     'checked.'),
    ('What are emerging careers?',
     'Newer and fast-growing careers in Canada, the US and worldwide, drawn from sources including LinkedIn, '
     'the World Economic Forum and the US Bureau of Labor Statistics, with the skills that transfer into them. '
     'The page also flags roles expected to shrink, so you can see both sides.'),
    ('Is there a free resume template?',
     'Yes. The BCN Free ATS Resume Template is a Canadian-format template that hiring software can read, with '
     'entry-level and senior versions and a short guide. No signup is needed.'),
    ('Is my resume private?',
     'Yes. Uploaded resumes get random filenames and are never served at a public web address. Resume files '
     'are deleted after six months without any activity on your account, and deleting your account removes '
     'your member data.'),
    ('Does BCN guarantee me a job or a referral?',
     'No. BCN never promises a job or an outcome. Talent Pool introductions only happen for a '
     'specific role and only with your specific yes for that role.'),
]


def faq_schema(faq=LANDING_FAQ):
    """FAQPage JSON-LD for a <script type="application/ld+json"> block."""
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq],
    }
    return safe_json(data)


# The same Organization the website describes (BlackCatalystNetwork/BCN-website: src/seo.ts), so search engines and AI tools
# see one BCN everywhere (Banks, 2026-11-29). The app is BCN's WebSite here, published by that Organization.
# Job seekers first while the website's For employers page is hidden (Banks, 2026-12-05); same text as `site.description`.
WEBSITE_ORG_DESCRIPTION = ('Black Catalyst Network helps Black professionals and skilled newcomers land meaningful work in Canada '
                           'faster, with free career tools, guides and webinars. Job seekers never pay.')


def organization_id():
    return settings.WEBSITE_URL.rstrip('/') + '/#organization'


def organization_schema(site_url):
    """Site-wide Organization + WebSite JSON-LD."""
    base = site_url.rstrip('/') + '/'
    website = settings.WEBSITE_URL.rstrip('/') + '/'
    data = {
        '@context': 'https://schema.org',
        '@graph': [
            # Legal name, founder, city and country (Banks, 2026-12-05), same as the website's src/seo.ts, so BCN
            # isn't confused with unrelated similarly named groups. City only: never a street address.
            {'@type': 'Organization', '@id': organization_id(), 'name': 'Black Catalyst Network',
             'legalName': 'Black Catalyst Network Inc.', 'alternateName': ['BCN', 'BCN Talent'],
             'url': website, 'logo': website + 'images/logo.png',
             'description': WEBSITE_ORG_DESCRIPTION,
             'email': 'info@blackcatalystnetwork.ca',
             'telephone': '+1-403-889-4257',
             'founder': {'@type': 'Person', 'name': 'Adebanke "Banks" Falade', 'url': website + 'our-story/'},
             'address': {'@type': 'PostalAddress', 'addressLocality': 'Calgary', 'addressRegion': 'AB',
                         'addressCountry': 'CA'},
             'areaServed': {'@type': 'Country', 'name': 'Canada'},
             # BCN's profiles as Banks confirms them; never guess (Banks, 2026-10-24)
             'sameAs': ['https://www.linkedin.com/company/black-catalyst-network/', 'https://www.facebook.com/Blackcatalystnetwork', 'https://x.com/blackcatalystIn',
                        'https://www.instagram.com/blackcatalystnetwork', 'https://www.youtube.com/@BlackCatalystNetwork',
                        'https://www.youtube.com/channel/UC8gldfwmjSV3zVTc_AdBaRA']},
            {'@type': 'WebSite', '@id': base + '#website', 'url': base, 'name': 'BCN career app',
             'publisher': {'@id': organization_id()}},
        ],
    }
    return safe_json(data)


# The app's free public tools: name and one-line description. Used for their WebApplication schema and
# llms.txt, so both say the same thing. Plain facts only: no figures, salaries or promised outcomes.
FREE_TOOLS = {
    'career_readiness': ('Career readiness hub', 'Prepare for applications, interviews, wage research and referrals; download a job tracker. No account needed.'),
    'app': ('BCN career app',
            'Upload your resume or list your skills to see the Canadian roles you fit, your skill gaps and next '
            'steps. Free, for Black professionals and skilled newcomers in Canada or planning to move here.'),
    'resume_check': ('Free Canadian resume check',
                     'Plain-language feedback on what Canadian employers leave out of resumes: date of birth, '
                     'photo, ID numbers, length and more. No account needed, and the file is never kept.'),
    'job_titles': ("What's my job called in Canada?",
                   'The names Canadian employers use for job titles from other countries, and the roles each '
                   'one matches.'),
    'skills_by_role': ('Skills employers ask for, by role',
                       'The skills, tools and certificates Canadian employers ask for in each role, and free ways '
                       'to build them.'),
    'work_while_you_qualify': ('Work while you qualify',
                              'For doctors, nurses, pharmacists, engineers, teachers and other licensed professionals: '
                              'roles you can start in Canada without a licence while you work toward one.'),
    'before_you_arrive': ('Moving to Canada? Prepare before you arrive',
                          'One starting point for people planning to move to Canada: find your Canadian job title, '
                          'check your resume, see your skill gaps and explore employers. Free.'),
    'resume_template': ('Free resume template',
                        'Word resume templates that hiring software can read (general, entry level and senior), plus a how-to guide.'),
}


def job_title_faq(name, canadian_title, note):
    """One question and answer for a job title page: the same words the page shows."""
    return faq_schema([(f'What is {name} called in Canada?', f'{canadian_title}. {note}'.strip())])


def free_tool_schema(site_url, path, name, description):
    """WebApplication JSON-LD for a free tool page, so search engines and AI tools can see it costs nothing."""
    base = site_url.rstrip('/') + '/'
    data = {
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': name,
        'url': base + path.lstrip('/'),
        'description': description,
        'applicationCategory': 'BusinessApplication',
        'operatingSystem': 'Any (web browser)',
        'isAccessibleForFree': True,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'CAD'},
        'audience': {'@type': 'Audience',
                     'audienceType': 'Black professionals and skilled newcomers in Canada or planning to move to Canada'},
        'publisher': {'@id': organization_id()},
    }
    return safe_json(data)


SEO_TITLE_MAX = 65


def seo_title(*options, suffix=' | BCN'):
    """A <title> that fits in search results: the first wording that fits with the site name, else the first
    that fits without it, else the last (shortest) one. Pass the wordings longest-wanted first."""
    for text in options:
        if len(text) + len(suffix) <= SEO_TITLE_MAX:
            return text + suffix
    for text in options:
        if len(text) <= SEO_TITLE_MAX:
            return text
    return options[-1]


def breadcrumb_schema(site_url, crumbs):
    """BreadcrumbList JSON-LD from [(name, path)], home first, this page last."""
    base = site_url.rstrip('/')
    data = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [{'@type': 'ListItem', 'position': n, 'name': name, 'item': base + path}
                            for n, (name, path) in enumerate(crumbs, 1)],
    }
    return safe_json(data)


def safe_json(data):
    # Escape <, > and & so nothing in the text can close the <script> tag
    text = json.dumps(data, ensure_ascii=False)
    return mark_safe(text.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026'))

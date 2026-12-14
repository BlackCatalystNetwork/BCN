"""Before you arrive (Banks, 2026-12-14, technical SEO sprint): one public entrance for people
planning to move to Canada. It is not a new tool or an article: it points to the free tools the
app already has, in the words people use when they search, and answers their common questions.

Rules: no new career facts, no salaries, demand or licensing claims, and no immigration advice
(the page sends visa and permit questions to the Government of Canada). The visible questions and
the FAQPage schema both come from PRE_ARRIVAL_FAQ, so they always match.
"""
from django.conf import settings
from django.shortcuts import render

from .faq import breadcrumb_schema, faq_schema

# Three stages (Banks, 2026-12-14): (heading, [(url name, link text, one line)]). Only tools that exist.
STAGES = [
    ('Understand your career options', [
        ('job_titles', 'Find my Canadian job title', 'What employers in Canada call the job you do now.'),
        ('skills_by_role', 'Explore my skill gaps', 'The skills, tools and certificates employers ask for, role by role.'),
        ('emerging', 'Explore emerging careers', 'Newer and growing careers, and the skills that transfer into them.'),
    ]),
    ('Prepare before you arrive', [
        ('resume_check', 'Check my resume', 'What Canadian employers leave out of a resume. No account needed.'),
        ('resume_template', 'Get a Canadian resume template', 'Word templates that hiring software can read.'),
        ('work_while_you_qualify', 'Jobs while you get licensed',
         'For licensed professions: roles you can start before you have a Canadian licence.'),
    ]),
    ('Explore the Canadian job market', [
        ('employer_directory', 'Explore Canadian employers', 'Employers in every province and territory, by field.'),
        ('register', 'Get my personalized career report',
         'The Canadian roles that match your experience, your skill gaps and next steps. Free account.'),
    ]),
]
TOOLS = [tool for _, tools in STAGES for tool in tools if tool[0] != 'register']

# Which cards need an account, so the page can say so plainly (SEO remediation, Banks 2026-12-14).
# Everything else on the page works without one.
NEEDS_ACCOUNT = {'register'}

# Optional preparation checklist (SEO remediation, Banks 2026-12-14): the same existing tools, as tasks
# a visitor can tick off and copy. Progress stays on their own device (static/js/checklist.js); nothing
# is sent to BCN and no account is needed. (task, url name, needs an account)
CHECKLIST = [
    ('Understand your options', [
        ('Find what your job is called in Canada', 'job_titles', False),
        ('See the skills employers ask for in roles like yours', 'skills_by_role', False),
        ('If your profession is licensed, see work you can start while you qualify',
         'work_while_you_qualify', False),
    ]),
    ('Prepare your resume', [
        ('Check your resume for what Canadian employers leave out', 'resume_check', False),
        ('Rewrite it with the free Canadian resume template', 'resume_template', False),
    ]),
    ('Plan your next steps', [
        ('Get your personalized career report and skill gaps', 'register', True),
        ('Research Canadian employers in your field', 'employer_directory', False),
        ('See which international employers hire people based in Canada', 'hiring_from_canada', False),
    ]),
]

# Official source for anything about visas, permits or permanent residence (checked 2026-12-14)
IRCC_URL = 'https://www.canada.ca/en/services/immigration-citizenship.html'

PRE_ARRIVAL_FAQ = [
    ('Can I use BCN before I move to Canada?',
     'Yes. The career app and the free tools work from anywhere. When you sign up, choose "Not in Canada yet", '
     'and you can see which Canadian roles match your experience before you arrive.'),
    ('Can BCN help me understand where my international experience fits?',
     'Yes. Upload your resume or list your skills, and the app matches you to Canadian job titles, shows the '
     'skills you already have and the gaps for each role. The score shows how closely your skills match a role; '
     'it is not a chance of being hired.'),
    ('Is the career assessment free?',
     'Yes. The career app and every tool on this page are free, and job seekers never pay.'),
    ('Do I need Canadian work experience?',
     'No. The app is built for experience gained outside Canada. It translates what you have done into the '
     'Canadian job titles and skills employers use.'),
    ('Do I need an account to use the free tools?',
     'No. The job title lookup, resume check, resume template, skills by role, work while you qualify and the '
     'employer directory need no account. Your personal career report needs a free account, so your results '
     'can be saved.'),
    ('Does BCN guarantee me a job?',
     'No. BCN never promises a job, an interview or any other outcome. The tools help you prepare; hiring '
     'decisions are made by employers.'),
    ('Does BCN help with visas or work permits?',
     'No. BCN does not give immigration advice. For visas, work permits and permanent residence, use the '
     'Government of Canada\'s official immigration pages on canada.ca.'),
]


def before_you_arrive_view(request):
    site = settings.SITE_URL
    from django.urls import reverse
    checklist, n = [], 0
    for heading, tasks in CHECKLIST:
        items = []
        for label, name, needs in tasks:
            n += 1
            items.append({'label': label, 'url': reverse(name), 'needs_account': needs, 'id': f'check-{n}'})
        checklist.append((heading, items))
    return render(request, 'screens/before_you_arrive.html', {
        'stages': STAGES, 'needs_account': NEEDS_ACCOUNT, 'checklist': checklist,
        'checklist_total': n,
        'faq': PRE_ARRIVAL_FAQ, 'faq_schema': faq_schema(PRE_ARRIVAL_FAQ), 'ircc_url': IRCC_URL,
        'breadcrumb_schema': breadcrumb_schema(site, [('BCN career app', '/'),
                                                      ('Before you arrive', request.path)]),
        'share_url': site.rstrip('/') + request.path,
        'share_text': 'Moving to Canada? Free career tools to prepare before you arrive, from Black Catalyst Network:',
    })

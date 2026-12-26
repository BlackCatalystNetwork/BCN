"""Career paths from member interviews: BCN's career knowledge base (Banks, 2026-12-12).

Every career-story interview feeds two things: the guide on the website, and one entry here.
The guide tells the story. The entry keeps the facts in one fixed shape, so the career app,
the job title pages and future guides can all use the same facts.

Rules for every entry:
- Only facts the interview (or the published guide) states. Never fill a gap with a guess:
  leave the list empty and ask in the next interview.
- No names (not the member, not people they mention), no pay figures, no salary or cost
  numbers, Canadian terms only. Employer names only where the guide already names them as
  places to look.
- What the member said and what BCN checked are kept apart. `licence` and `certificates`
  hold what the member said; `checked` holds what BCN confirmed with the regulator or the
  certificate body itself, with the link and the date. A licence fact goes on a public page
  only once it is in `checked`.
- `app_role_ids` are role ids in the career app (seed_jobs). A role the app doesn't have yet
  goes in `missing_from_app` instead, so we can see which roles members actually move into.

Fields (the interview template asks one question for each):
  id                   short name for the path
  from_role            what they did before Canada
  from_where           where they trained or worked before
  to_role              what they do now in Canada
  path_in_canada       each job title in Canada, in order
  canadian_titles      titles to search for in Canada for this kind of work
  app_role_ids         matching roles in the career app
  missing_from_app     roles on this path the app doesn't have yet
  key_skills           skills that got them hired or that they use most
  certificates         [{'name', 'value': needed | helped | not needed | next | skip, 'said'}]
  licence              {'needed', 'regulator', 'protected_title', 'steps'} or None
  training             study or courses in Canada
  employer_expectations what employers looked for
  barriers             what made it hard
  where_to_look        kinds of employers, sectors and job sites
  time_to_first_job    in their words
  advice               their advice to others making the move
  source               {'kind', 'guide', 'title', 'published', 'interviewee'} (title: short
                       name of the story, shown on the match card)
  checked              [{'fact', 'source', 'date', 'result'}] facts BCN confirmed

Template for new interviews: core/data/career_interview_template.md.
"""

CERT_VALUES = {'needed', 'helped', 'not needed', 'next', 'skip'}

FIELDS = (
    'id', 'from_role', 'from_where', 'to_role', 'path_in_canada', 'canadian_titles', 'app_role_ids',
    'missing_from_app', 'key_skills', 'certificates', 'licence', 'training', 'employer_expectations',
    'barriers', 'where_to_look', 'time_to_first_job', 'advice', 'source', 'checked',
)

MEMBER = 'Anonymous BCN community member'

CAREER_PATHS = [
    {
        'id': 'food_scientist_to_product_development',
        'from_role': 'Food scientist, head of R&D and production at a food manufacturer',
        'from_where': 'Nigeria',
        'to_role': 'Manager of Product Development (food)',
        'path_in_canada': ['Customer care (while applying)', 'Product development roles on contract',
                           'Manager of Product Development'],
        'canadian_titles': ['Product Developer', 'Product Development Scientist', 'Manager of Product Development'],
        'app_role_ids': ['food_product_developer', 'food_safety_specialist'],
        'missing_from_app': [],
        'key_skills': ['Food product development', 'Production', 'Regulatory compliance',
                       'Showing results on the résumé, not duties'],
        'certificates': [
            {'name': 'Any certification', 'value': 'not needed',
             'said': 'She did not need any certifications to reach manager.'},
            {'name': 'WES evaluation', 'value': 'not needed',
             'said': 'Employers never asked for it; she only needed it for her IRCC application.'},
        ],
        'licence': None,
        'training': ["Her master's in food science from home was enough; she dropped a diploma she had accepted."],
        'employer_expectations': ['Results: cost, shelf life, compliance and speed to market',
                                  'An achievement-led résumé'],
        'barriers': ['A niche field with few postings', 'Work goes through more stakeholders and approvals than at home',
                     'Newcomers undersell their experience from home'],
        'where_to_look': ['Large food and consumer goods companies',
                          'Flavour houses, ingredient suppliers and co-manufacturers (the guide names Givaudan, IFF and Kerry)',
                          'LinkedIn', "Company job boards (register on the boards of companies you want)"],
        'time_to_first_job': 'About 8 months after arriving, applying cold with no referrals.',
        'advice': ['Put your full scope on your résumé from day one.', 'Turn every "responsible for" line into a result.',
                   'Check what roles ask for before going back to school.', "Don't rule out contracts.",
                   "Apply for the jobs you're qualified for."],
        'source': {'kind': 'interview', 'guide': '/resources/food-scientist-to-product-development-manager-in-canada/',
                   'title': 'Food scientist to product development manager',
                   'published': '2026-11-22', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'soil_technician_to_pricing_analyst',
        'from_role': 'Soil technician (geology graduate)',
        'from_where': 'Nigeria',
        'to_role': 'Pricing Analyst at a national retailer',
        'path_in_canada': ['Live chat customer service', 'Census interviewer (door to door)', 'Seasonal data entry',
                           'Federal government role', 'Pricing Analyst'],
        'canadian_titles': ['Pricing Analyst'],
        'app_role_ids': ['pricing_analyst', 'data_analyst', 'data_entry_clerk'],
        'missing_from_app': [],
        'key_skills': ['Excel', 'Power BI', 'Python', 'Critical thinking', 'Being analytical', 'Being teachable'],
        'certificates': [],
        'licence': None,
        'training': ['Two-year college program in data science and machine learning'],
        'employer_expectations': ['Whether they can work with you; most technical skills can be taught',
                                  'Knowing the industry terms (for example key value items) and the company numbers'],
        'barriers': ['No industry experience in retail', 'Government hiring takes a long time',
                     'Government jobs check finances before a security clearance'],
        'where_to_look': ['Retailers', 'HiringCafe (where the posting was found)'],
        'time_to_first_job': 'Not stated for pricing; the first interview came a couple of weeks after applying.',
        'advice': ['Build personal projects in the field you want.', 'Put your best project at the top of your resume.',
                   "Learn the industry's language.", "Study the company's numbers before the interview.",
                   'Be patient with government hiring, and keep working while you wait.'],
        'source': {'kind': 'interview', 'guide': '/resources/soil-technician-to-pricing-analyst-in-canada/',
                   'title': 'Soil technician to pricing analyst',
                   'published': '2026-11-29', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'business_analyst_to_grc',
        'from_role': 'Business Analyst, then Project Manager and Scrum Master',
        'from_where': 'Not stated',
        'to_role': 'Cyber Risk and Compliance Analyst (GRC)',
        'path_in_canada': ['Business Analyst', 'Project Manager', 'Scrum Master', 'Cyber Risk and Compliance Analyst'],
        'canadian_titles': ['Cyber Risk and Compliance Analyst', 'GRC Analyst'],
        'app_role_ids': ['business_analyst', 'project_manager', 'it_risk_grc_analyst'],
        'missing_from_app': [],
        'key_skills': ['Analysis (finding gaps in controls)', 'Risk management', 'Stakeholder management',
                       'Moving a business to a future state (gap analysis, roadmap, remediation)',
                       'Explaining risk to senior leaders', 'ISO 27001, SOC 2 and NIST'],
        'certificates': [
            {'name': 'ISC2 Certified in Cybersecurity (CC)', 'value': 'helped', 'said': 'His foundation; it was free for him.'},
            {'name': 'CompTIA Security+', 'value': 'helped', 'said': 'His pick if you have to pay for a first certificate.'},
            {'name': 'ISO 27001 Foundation', 'value': 'helped', 'said': 'The GRC-specific one.'},
            {'name': 'Microsoft SC-900, SC-300, AZ-500', 'value': 'helped', 'said': 'Hands-on with the controls GRC teams assess.'},
            {'name': 'PMP', 'value': 'helped', 'said': 'Earned it to move into project management.'},
            {'name': 'CISSP', 'value': 'next', 'said': 'Preparing for it.'},
        ],
        'licence': None,
        'training': ['Six-month mentor-led GRC project: built a risk register from scratch',
                     'Free learning: YouTube, cybersecurity podcasts, people on X'],
        'employer_expectations': ['Understanding risk', 'Clear communication at executive level',
                                  'Knowing how security controls work, without needing a technical background'],
        'barriers': ['Turning concepts into how the work happens day to day (first interviews went badly)',
                     'Imposter syndrome as a career changer', 'Businesses group all cyber roles as "technical"'],
        'where_to_look': ['Companies that build cloud-hosted apps and need ISO 27001 or SOC 2'],
        'time_to_first_job': 'About a year of active search: close to 300 applications and roughly 17 interviews.',
        'advice': ['Talk to people already in the role about their day.', 'Do projects over more certificates.',
                   'Audit a company you know against ISO 27001 and NIST.', 'Lead with risk in interviews.',
                   'Tell your past roles as one story.'],
        'source': {'kind': 'interview', 'guide': '/resources/ba-to-pm-to-grc-cybersecurity-governance/',
                   'title': 'Business analyst to cybersecurity governance (GRC)',
                   'published': '2026-11-22', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'project_manager_to_technical_program_manager',
        'from_role': 'Network engineer, then release and DevOps engineer and Delivery Manager',
        'from_where': 'Nigeria',
        'to_role': 'Technical Program Manager (healthcare: cybersecurity, infrastructure and network)',
        'path_in_canada': ['Project Manager', 'Technical Program Manager'],
        'canadian_titles': ['Technical Program Manager', 'IT Project Manager'],
        'app_role_ids': ['technical_program_manager', 'project_manager', 'devops_cloud'],
        'missing_from_app': [],
        'key_skills': ['Software development', 'Cloud', 'Networking', 'Project and program management',
                       'Estimating work and seeing technical dependencies', 'Business acumen', 'Giving leaders visibility'],
        'certificates': [
            {'name': 'PMP', 'value': 'needed', 'said': 'The base expectation for a project manager.'},
            {'name': 'CCNA', 'value': 'helped', 'said': 'Got him his first network engineer job at home.'},
            {'name': 'Agile certificates', 'value': 'helped', 'said': 'Some value in startup-style organizations.'},
            {'name': 'Release Train Engineer', 'value': 'helped', 'said': 'Particularly useful.'},
            {'name': 'CISSP, a program management certificate, TOGAF', 'value': 'next', 'said': 'Looking at these next.'},
        ],
        'licence': None,
        'training': [],
        'employer_expectations': ['Driving visibility for busy leaders', 'Communicating with impact',
                                  'Showing the right level of technical depth for the job on the resume'],
        'barriers': ['Missing hands-on engineering work'],
        'where_to_look': ['Healthcare organizations (few project managers there understand IT in depth)'],
        'time_to_first_job': 'Not stated.',
        'advice': ['Group projects into a program focused on outcomes.', 'Keep upskilling; side projects count.',
                   'Learn business acumen, not just technical depth.'],
        'source': {'kind': 'interview', 'guide': '/resources/project-manager-to-technical-program-manager-in-canada/',
                   'title': 'Project manager to technical program manager',
                   'published': '2026-11-24', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'electrical_engineer_to_data_scientist',
        'from_role': 'Electrical engineering graduate',
        'from_where': 'Not stated',
        'to_role': 'Senior Data Scientist',
        'path_in_canada': ["Master's student (machine learning and computer vision)", 'Risk and fraud data science in fintech',
                           'Consulting', 'Senior Data Scientist'],
        'canadian_titles': ['Data Scientist', 'Product Data Scientist', 'Marketing Data Scientist'],
        'app_role_ids': ['data_scientist'],
        'missing_from_app': [],
        'key_skills': ['A/B testing (power, sample size, guardrail metrics)', 'Quasi-experiments', 'Uplift modelling',
                       'Marketing mix models', 'Credit risk models', 'Metric design', 'Turning analysis into a decision'],
        'certificates': [],
        'licence': None,
        'training': ["Master's in Canada", 'Free books: Causal Inference for the Brave and True, The Effect, The Mixtape'],
        'employer_expectations': ['Asking the right questions before touching the data',
                                  'Saying "ship it" or "don\'t" and backing it up', 'Impact, not a list of tools'],
        'barriers': ['Employers lean toward people who live nearby (most roles are hybrid)',
                     'Saying "we" so often that employers cannot tell what you did'],
        'where_to_look': ['Campus recruiting, new grad programs and internships (while studying)',
                          'Product and marketing data science teams'],
        'time_to_first_job': "First full-time offer came while still doing the master's.",
        'advice': ['Learn A/B testing properly before causal forests.', 'Pick a lane: product or marketing.',
                   'Write projects up as a one-page memo to a vice-president.', 'Write experience from home like it counts.'],
        'source': {'kind': 'interview', 'guide': '/resources/causal-modelling-for-data-scientists-in-canada/',
                   'title': 'Electrical engineer to senior data scientist',
                   'published': '2026-12-01', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'construction_management_to_procurement',
        'from_role': 'Construction management graduate',
        'from_where': 'Outside Canada',
        'to_role': 'People leader in procurement',
        'path_in_canada': ['Buyer (university work-study)', 'Policy Officer', 'Purchasing Officer', 'People leader in procurement'],
        'canadian_titles': ['Buyer', 'Purchasing Officer', 'Procurement Officer'],
        'app_role_ids': ['procurement_officer', 'supply_chain_coordinator'],
        'missing_from_app': [],
        'key_skills': ['Project management mindset', 'A clear procurement plan', 'Stakeholder management',
                       'Critical thinking', 'Market research and supplier evaluation', 'Contract terms and supplier performance'],
        'certificates': [
            {'name': 'PMP', 'value': 'helped',
             'said': 'Start here: the one employers ask for most; certificates often decide the shortlist.'},
        ],
        'licence': None,
        'training': ['College postgraduate program in supply chain and global logistics', 'MBA at a Canadian university'],
        'employer_expectations': ['How you work matters more than any one tool', 'Depth in one specialty'],
        'barriers': ['Trying to advance before mastering the fundamentals'],
        'where_to_look': ['Public sector (procurement)', 'Transportation companies (logistics)',
                          'Manufacturing (production planning)', 'University work-study programs'],
        'time_to_first_job': 'Not stated; the first role came through work-study during the MBA.',
        'advice': ['Choose one specialty: procurement or logistics, not both.',
                   'Tailor your resume to 20 postings for the role you want.', 'Find at least three mentors.'],
        'source': {'kind': 'interview', 'guide': '/resources/construction-management-to-procurement-in-canada/',
                   'title': 'Construction management to procurement leader',
                   'published': '2026-12-06', 'interviewee': MEMBER},
        'checked': [
            {'fact': 'PMP needs 36 months leading projects in the past eight years (with a four-year degree) '
                     'and 35 hours of project management training',
             'source': 'https://www.pmi.org/certifications/project-management-pmp', 'date': '2026-12-12',
             'result': 'Matches PMI.'},
        ],
    },
    {
        'id': 'risk_analyst_to_market_liquidity_risk',
        'from_role': 'Bank graduate trainee, then market and liquidity risk',
        'from_where': 'Nigeria',
        'to_role': 'AVP, market and liquidity risk, at an international bank',
        'path_in_canada': ['Associate, risk management', 'AVP, market and liquidity risk'],
        'canadian_titles': ['Market Risk Analyst', 'Liquidity Risk Analyst', 'Associate, Risk Management'],
        'app_role_ids': ['market_liquidity_risk_analyst', 'enterprise_risk_analyst'],
        'missing_from_app': [],
        'key_skills': ['Market and liquidity risk', 'Credit and operational risk', 'Daily, weekly and monthly risk reports',
                       'Presenting risk to senior management', 'Excel',
                       'Python or SQL where relevant to the target role'],
        'certificates': [
            {'name': 'CFA', 'value': 'helped', 'said': 'Completing the CFA program helped him move into risk in Nigeria. He believes it also helped him secure an interview in Canada.'},
            {'name': 'Part-time MBA in Canada', 'value': 'skip',
             'said': 'Little short-term career impact for him; he would probably spend that time building technical skills instead.'},
        ],
        'licence': None,
        'training': ['Learned basic Python before moving after reviewing Canadian job postings',
                     'Part-time MBA in Canada (his own verdict: little short-term benefit)'],
        'employer_expectations': ['Results above target every year', 'Visible work in front of senior leaders',
                                  'Tool requirements vary: Excel is his main tool; larger banks may request Python or SQL'],
        'barriers': ["In his experience, some large domestic banks were less flexible about overseas experience",
                     'No professional network after the move'],
        'where_to_look': ['International banks operating in Canada', 'Smaller institutions and global subsidiaries'],
        'time_to_first_job': 'Recruiter screening and technical interview from Nigeria; offer after final in-person interviews in Canada.',
        'advice': ['Compare Canadian job postings with your skills months before moving.',
                   'Prepare examples of market and liquidity risk decisions and scenarios.',
                   'Choose credentials and tools based on actual role requirements.',
                   'Consider international banks alongside domestic banks.',
                   'Start interviewing before you land.', 'Make your work visible once you are hired.'],
        'source': {'kind': 'interview', 'guide': '/resources/from-risk-analyst-nigeria-to-avp-risk-management-canada/',
                   'title': 'Risk analyst to AVP, market and liquidity risk',
                   'published': '2026-12-05', 'interviewee': MEMBER},
        'checked': [],
    },
    {
        'id': 'electrical_engineer_to_peng',
        'from_role': 'Instrumentation and controls engineer at a power plant',
        'from_where': 'Nigeria',
        'to_role': 'Professional Engineer (P.Eng) in power generation, Manitoba',
        'path_in_canada': ['Technical services specialist at a bus manufacturer', 'Engineer at a power generation company'],
        'canadian_titles': ['Engineer-in-Training (EIT)', 'Technical Services Specialist', 'Electrical Designer',
                            'Project Engineer'],
        'app_role_ids': [],
        'missing_from_app': ['Electrical engineer (engineering roles are out of the app on purpose: licensing)'],
        'key_skills': ['Instrumentation and controls', 'PLCs', 'Knowing Canadian standards and regulations'],
        'certificates': [
            {'name': 'WES evaluation', 'value': 'not needed',
             'said': 'He mapped his coursework against the Canadian curriculum instead.'},
        ],
        'licence': {
            'needed': True, 'regulator': 'Engineers Geoscientists Manitoba', 'protected_title': 'P.Eng',
            'steps': ['Engineer-in-Training (EIT) first', 'Map your coursework to the Canadian curriculum',
                      'Pass the NPPE (law and ethics)', 'Write a technical report',
                      'Work experience confirmed by P.Eng colleagues or supervisors, at least one year in Canada',
                      'Apply on your own; there is no company route'],
        },
        'training': [],
        'employer_expectations': ['Experience from home in the same field', 'Familiarity with Canadian standards'],
        'barriers': [],
        'where_to_look': ['Oil and gas', 'Power generation and distribution', 'Food and agricultural processing'],
        'time_to_first_job': 'Interviews within a week of landing, an offer within three weeks (applied from Nigeria for '
                             'seven months before).',
        'advice': ['Start applying months before you land, with a Canadian phone number.',
                   'Lead with your experience from home.', 'Show you know Canadian standards.'],
        'source': {'kind': 'interview', 'guide': '/resources/electrical-engineer-nigeria-to-canada/',
                   'title': 'Electrical engineer to P.Eng',
                   'published': '2026-10-25', 'interviewee': MEMBER},
        'checked': [
            {'fact': 'Work experience for P.Eng in Manitoba',
             'source': 'https://www.enggeomb.ca/WorkExperience.html', 'date': '2026-12-12',
             'result': 'Engineers Geoscientists Manitoba asks for four years in total with at least one year in Canada '
                       '(the member remembered five). Its page says these rules apply until applicants move to a '
                       'competency-based assessment, so check again before quoting them.'},
            {'fact': 'NPPE is required for P.Eng', 'source': 'https://www.enggeomb.ca/PPE.html', 'date': '2026-12-12',
             'result': 'Matches.'},
        ],
    },
    {
        'id': 'architect_to_architectural_designer',
        'from_role': 'Registered architect and former firm owner',
        'from_where': 'Nigeria',
        'to_role': 'Architectural Designer',
        'path_in_canada': ['Architectural Designer'],
        'canadian_titles': ['Architectural Designer', 'Intern Architect', 'Architectural Technologist',
                            'BIM or Revit Specialist', 'Architecture Project Coordinator'],
        'app_role_ids': ['architect', 'project_coordinator', 'project_manager'],
        'missing_from_app': [],
        'key_skills': ['Design and client work', 'Canadian building codes and bylaws', 'Wood-frame and building envelope details',
                       'Working drawings and code-compliant details'],
        'certificates': [],
        'licence': {
            'needed': True, 'regulator': 'Provincial association (AAA in Alberta, OAA, AIBC, OAQ)',
            'protected_title': 'Architect',
            'steps': ['CACB academic certification, then the Internship in Architecture Program '
                      '(3,720 supervised hours, the ExAC, provincial courses and an interview)',
                      'Or BEFA, only with seven years of post-licensure experience in the last 12 years'],
        },
        'training': [],
        'employer_expectations': ['Willingness to unlearn and relearn local standards'],
        'barriers': ['Different materials and climate (wood framing, layered building envelope)',
                     'Hitting a wall at final interviews for project coordinator and project manager roles',
                     'Pressure to stay in survival jobs'],
        'where_to_look': ['Architecture firms', 'Residential, interior or kitchen design (a stepping stone)'],
        'time_to_first_job': 'Four weeks after switching to architectural designer applications (two months before that '
                             'on coordinator and manager roles).',
        'advice': ['Apply for roles that use your core strengths.', "Don't let a survival job become the plan.",
                   'Use "Architectural Designer", never "Architect", until you are registered.'],
        'source': {'kind': 'interview', 'guide': '/resources/nigerian-architect-to-working-in-canada/',
                   'title': 'Architect to architectural designer',
                   'published': '2026-10-24', 'interviewee': MEMBER},
        'checked': [
            {'fact': 'BEFA needs seven years of post-licensure experience in the last 12 years and six months of '
                     'Canadian experience before the interview',
             'source': 'https://befa-aeve.ca/eligibility-requirements/', 'date': '2026-12-12', 'result': 'Matches.'},
        ],
    },
]


def by_id(path_id):
    return next((p for p in CAREER_PATHS if p['id'] == path_id), None)


def paths_for_role(role_id):
    """Career paths whose member reached or passed through this app role."""
    return [p for p in CAREER_PATHS if role_id in p['app_role_ids']]


def stories_for_role(role_id, limit=2):
    """Member stories to link from a match card: [{'title', 'url'}], where the member reached this role
    or passed through it. The role they reached comes first."""
    from django.conf import settings
    paths = sorted(paths_for_role(role_id), key=lambda p: p['app_role_ids'].index(role_id))
    base = settings.WEBSITE_URL.rstrip('/')
    return [{'title': p['source']['title'], 'url': base + p['source']['guide']} for p in paths[:limit]]


def missing_roles():
    """Roles members moved into that the app doesn't have yet, with the path that shows it."""
    return [(role, p['id']) for p in CAREER_PATHS for role in p['missing_from_app']]

"""Market scan, October 22, 2026 (Banks): 251 live Canadian postings for 49 of the 50 roles in jobs_lanes.py
(the Regulatory Affairs Associate lane, added 2026-12-09, has no scan entry yet),
from Canada Job Bank first, then Indeed Canada and LinkedIn public listings (3-8 per role).

seed_jobs applies these on top of each role's definition. What changes:
- 'supporting': replaces the role's supporting skills. Generic ones (teamwork, attention to detail) give
  way to what postings actually named, often software. Kept to 3-5 so scores aren't diluted.
- 'core': replaces the core skills, only where postings clearly disagreed with ours.
- 'note': added to the role's "In Canadian words" text.

Not copied from the scan: its long skill phrases (resumes don't use that wording) and its "required"
certificate flags, many of which apply only in BC, Ontario or Quebec, or to one stream of a job.
Certificates stay Alberta-first as set in jobs_lanes.py. Repeat the scan every few months and update
this file. Thin evidence (flagged in the scan): small_business_owner, photographer,
community_support_worker, mental_health_counsellor, mortgage_agent.
"""

SCAN_DATE = '2026-10-22'

MARKET_SCAN = {
    # ── Health, care & community ──
    'registered_nurse': {
        'supporting': ['Electronic health records', 'Patient education', 'IV therapy', 'Wound care', 'Triage'],
        'note': 'Postings also ask for BLS (Basic Life Support); acute care adds ACLS.'},
    'licensed_practical_nurse': {
        'supporting': ['Infection prevention and control', 'Patient education', 'IV therapy', 'Phlebotomy',
                       'Palliative care'],
        'note': 'In Ontario the same job is called Registered Practical Nurse (RPN).'},
    'personal_support_worker': {
        'supporting': ['Meal preparation', 'First aid and CPR', 'Dementia care', 'Mobility assistance'],
        'note': 'Most postings ask for First Aid and CPR, a vulnerable-sector check and a TB test. Some '
                'employers accept foreign-trained nurses and nursing students in place of the certificate.'},
    'medical_laboratory_technologist': {
        'supporting': ['Laboratory information systems', 'Microscopy', 'Phlebotomy', 'Hematology',
                       'Clinical microbiology']},
    'pharmacy_technician': {
        'supporting': ['Patient service', 'Compounding', 'Insurance billing', 'Vaccine storage (cold chain)']},
    'physiotherapist': {
        'supporting': ['Patient education', 'Rehabilitation', 'Outcome measures', 'Discharge planning']},
    'social_worker': {
        'supporting': ['Trauma-informed practice', 'Advocacy', 'Cultural competence', 'Psychosocial assessment'],
        'note': 'Alberta also registers social workers with a diploma; health-authority case manager roles '
                'usually want an MSW.'},
    'mental_health_counsellor': {
        'supporting': ['Group facilitation', 'Trauma-informed practice', 'Cognitive behavioural therapy (CBT)',
                       'Substance use support'],
        'note': 'Rules differ by province: Ontario, Quebec, Nova Scotia and New Brunswick regulate the title; '
                'elsewhere employers usually ask for association membership, such as CCPA.'},
    'early_childhood_educator': {
        'note': 'Postings also ask for Emergency Child Care First Aid and CPR, and a criminal record and child '
                'intervention check.'},
    'medical_office_assistant': {
        'supporting': ['Medical billing', 'Confidentiality', 'Microsoft Office', 'Patient registration'],
        'note': 'Health authorities may test typing speed (around 40 words per minute). Some call this job '
                '"Unit Clerk".'},
    'paramedic': {
        'supporting': ['Crisis communication', 'IV therapy', 'Defibrillation', 'Oxygen therapy']},
    'settlement_worker': {
        'supporting': ['Languages other than English', 'Interpretation', 'Referrals', 'Workshop facilitation'],
        'note': 'Postings often ask for a community language (such as Arabic, Swahili, Somali, Punjabi, Hindi '
                'or Urdu) as well as English: a real advantage for newcomers. Many also ask for a driver\'s '
                'licence to take clients to appointments. In Alberta, AAISA certification is an asset.'},
    'community_support_worker': {
        'supporting': ['Mental health first aid', 'Trauma-informed practice', 'First aid and CPR',
                       'Activities of daily living']},
    'employment_counsellor': {
        'supporting': ['Labour market research', 'Group facilitation', 'Case notes', 'Barriers to employment']},

    # ── Transport, manufacturing & production ──
    'truck_driver': {
        'supporting': ['Customer service', 'Defensive driving', 'Electronic logging device (ELD)',
                       'Dangerous goods (TDG)'],
        'note': 'Class 1 in Alberta is the same as AZ in Ontario. TDG is needed only for dangerous goods.'},
    'warehouse_associate': {
        'core': ['Order picking', 'Shipping and receiving', 'Inventory management', 'Workplace safety',
                 'Packing and labelling'],
        'supporting': ['Handheld scanners', 'Pallet jack', 'Warehouse management system (WMS)',
                       'Forklift operation']},
    'forklift_operator': {
        'supporting': ['Inventory management', 'Handheld scanners', 'Reach truck', 'WHMIS'],
        'note': 'There is no government forklift licence in Canada: the certificate comes from a short '
                'employer or training-school course.'},
    'machine_operator': {
        'supporting': ['Reading work orders', 'Measuring tools', 'Reading blueprints', 'Lean manufacturing']},
    'manufacturing_quality_inspector': {
        'supporting': ['ISO 9001', 'Root cause analysis', 'Reading drawings', 'GD&T', 'Nonconformance reports']},
    'production_supervisor': {
        'supporting': ['Lean manufacturing', 'Root cause analysis', 'Scheduling', 'Six Sigma']},
    'dispatcher': {
        'core': ['Scheduling', 'Route planning', 'Radio and phone communication', 'Problem solving',
                 'Dispatch software (TMS)'],
        'supporting': ['GPS tracking', 'Data entry', 'Load boards (DAT or Loadlink)', 'Bills of lading'],
        'note': 'This is an office job: postings did not ask for a driver\'s licence.'},
    'cook': {
        'supporting': ['Menu planning', 'Inventory management', 'Allergy-safe cooking', 'Banquet and buffet service'],
        'note': 'The real entry requirement is a food handler or food safety certificate. Red Seal is preferred, '
                'and asked for mainly in hospitals and other institutions.'},

    # ── Retail, hospitality, sales & services ──
    'retail_sales_associate': {
        'supporting': ['Upselling', 'Inventory management', 'Visual merchandising', 'Loss prevention']},
    'store_manager': {
        'supporting': ['Merchandising', 'Loss prevention', 'Budgeting', 'Hiring', 'Sales reporting']},
    'sales_representative': {
        'supporting': ['Relationship building', 'Product knowledge', 'Cold calling', 'Pipeline management']},
    'real_estate_agent': {
        'supporting': ['CRM software', 'Marketing', 'MLS', 'Lead generation'],
        'note': 'Most real estate work is paid by commission, not salary.'},
    'insurance_broker': {
        'supporting': ['CRM software', 'Sales', 'Claims support', 'Cross-selling',
                       'Broker management systems (Epic or Compu-Quote)'],
        'note': 'Life and health insurance need a separate licence (LLQP).'},
    'mortgage_agent': {
        'supporting': ['Credit analysis', 'Sales', 'CRM software', 'Debt service ratios'],
        'note': 'Some salaried mortgage underwriter and administrator jobs hire before you are licensed and '
                'pay for the course.'},
    'food_service_supervisor': {
        'supporting': ['Inventory management', 'Training staff', 'Point of sale', 'Cost control']},
    'hotel_front_desk_agent': {
        'supporting': ['Hotel software (Opera)', 'Languages other than English', 'Upselling', 'Night audit'],
        'note': 'Opera is the hotel software most postings name. Postings also say "Guest Service Agent".'},
    'security_guard': {
        'supporting': ['CCTV monitoring', 'Customer service', 'First aid and CPR', 'De-escalation'],
        'note': 'Many postings require First Aid and CPR as well as the security licence.'},
    'property_manager': {
        'supporting': ['Budgeting', 'Property management software (Yardi)', 'Vendor management',
                       'Residential Tenancies Act'],
        'note': 'Yardi is the software postings name most often.'},
    'bookkeeper': {
        'supporting': ['Payroll', 'Excel', 'Sage 50', 'Government remittances', 'Financial statements']},
    'recruiter': {
        'supporting': ['LinkedIn Recruiter', 'Employment standards', 'Negotiation', 'Boolean search']},
    'facilities_manager': {
        'supporting': ['Space planning', 'Work order systems (CMMS)', 'Contract management',
                       'Preventive maintenance']},
    'receptionist': {
        'supporting': ['Mail handling', 'Confidentiality', 'Meeting room booking', 'Payment processing']},
    'small_business_owner': {
        'supporting': ['Sales', 'Social media', 'Supplier management', 'Cash flow management']},

    # ── Science, environment, agriculture & animals ──
    'laboratory_technician': {
        'supporting': ['Quality control', 'Chemistry', 'LIMS', 'Standard operating procedures (SOPs)'],
        'note': 'Industrial and environmental labs ask for a science diploma; medical labs are a separate '
                'regulated job (see Medical Laboratory Technologist).'},
    'environmental_technician': {
        'supporting': ['GIS', 'Report writing', 'Environmental regulations', 'Groundwater sampling',
                       'Chain of custody'],
        'note': 'A driver\'s licence is effectively required for field work. In Alberta, C.E.T. eligibility '
                '(ASET) is an asset.'},
    'veterinary_technician': {
        'supporting': ['Radiography', 'Anaesthesia monitoring', 'Record keeping', 'Venipuncture'],
        'note': 'Registration usually needs the VTNE, the national veterinary technician exam.'},
    'farm_supervisor': {
        'supporting': ['Agronomy', 'Animal health', 'Scheduling', 'Biosecurity']},
    'food_safety_specialist': {
        'supporting': ['Root cause analysis', 'Sanitation programs', 'Allergen management', 'CFIA inspections'],
        'note': 'Food plants also name BRCGS or other GFSI audit schemes.'},

    # ── Creative, language & built environment ──
    'graphic_designer': {
        'supporting': ['Figma', 'Print production', 'Motion graphics', 'Canva'],
        'note': 'A portfolio is required: most postings won\'t consider you without one.'},
    'videographer_video_editor': {
        'supporting': ['Motion graphics', 'Colour grading', 'Social media video', 'DaVinci Resolve or Final Cut'],
        'note': 'A portfolio or demo reel is required: some postings say applications without one are not '
                'considered.'},
    'photographer': {
        'supporting': ['Adobe Lightroom', 'Adobe Photoshop', 'Marketing', 'Booking and invoicing'],
        'note': 'Field, product and real estate jobs usually want a driver\'s licence and your own camera gear.'},
    'translator_interpreter': {
        'supporting': ['Translation software (Trados or memoQ)', 'Terminology research', 'Confidentiality',
                       'Subtitling'],
        'note': 'Translator jobs mostly want English and French; community and medical interpreting uses many '
                'other languages.'},
    'technical_writer': {
        'supporting': ['Markdown or HTML', 'MadCap Flare', 'Confluence', 'Version control'],
        'note': 'MadCap Flare is the tool postings name most often.'},
    'architect': {
        'supporting': ['Building envelope', 'Client communication', 'SketchUp', 'Specifications writing']},
    'urban_planner': {
        'supporting': ['Zoning bylaws', 'Report writing', 'Data analysis', 'Stakeholder engagement'],
        'note': 'RPP is required for senior roles; junior roles accept candidate membership.'},
}


# ── Audit of the original roles, October 22, 2026 (409 postings; Banks, 2026-10-23) ──
# Same rules as above, plus 'title' (display title), 'certs' (missing_certifications) and 'cap'
# (max_score_without_cert). Certificates the market treats as preferred are no longer gates. Background
# checks, driver's licences and security clearances go in notes, not certificates, so they don't lower
# scores. Not applied: the audit's banking reading of client_services_officer (ours is the government job).
GENAI = 'Generative AI tools (e.g. Microsoft Copilot, ChatGPT)'

AUDIT_2026_10 = {
    # Finance & banking
    'aml_analyst': {
        'certs': ['CAMS (preferred)'], 'cap': 85,
        'supporting': ['Sanctions screening', 'Excel', 'Power BI', 'Report writing', 'SQL'],
        'note': 'CAMS helps, but banks don\'t require it at analyst level.'},
    'financial_analyst': {
        'certs': ['CPA or CFA (preferred)'], 'cap': 85,
        'core': ['Financial modelling', 'Financial reporting', 'IFRS standards', 'Excel (advanced)', 'Variance analysis'],
        'supporting': ['Budgeting and forecasting', 'Power BI', 'SAP or JD Edwards', 'Anaplan'],
        'note': 'Postings split into FP&A (budgets and forecasts) and accounting and reporting jobs.'},
    'business_analyst': {
        'note': 'Banks also post this as "Business Systems Analyst". Certificates are rarely asked for; experience is.'},
    'compliance_officer': {
        'certs': ['CAMS or CSC (preferred)'], 'cap': 85,
        'core': ['Regulatory compliance', 'Policy development', 'Surveillance and monitoring', 'Regulatory reporting',
                 'KYC/KYB'],
        'supporting': ['Risk assessment', 'Investigation', 'Training delivery', 'Excel'],
        'note': 'Securities compliance jobs require the Canadian Securities Course (CSC); elsewhere certificates are an asset.'},
    'research_analyst': {
        'title': 'Research Analyst / Equity Research Associate',
        'core': ['Financial modelling', 'Financial statement analysis', 'Valuation (DCF)', 'Market research',
                 'Report writing'],
        'supporting': ['Bloomberg terminal', 'Excel advanced', 'Capital IQ', 'Presentation skills'],
        'note': 'In Canada the entry job is usually "Equity Research Associate". CFA is expected in progress, not required.'},
    'quant_analyst': {
        'supporting': ['Monte Carlo simulation', 'SQL', 'Credit risk modeling', 'Machine learning'],
        'note': 'Three kinds of job use this title: risk and stress-testing models, trading-desk pricing, and data '
                'science. Check which one a posting means.'},
    'quant_developer': {'supporting': ['SQL', 'Git/version control', 'Monte Carlo simulation', 'Java']},
    'model_validation_analyst': {
        'supporting': ['SQL', 'OSFI guidelines (E-23, Basel III)', 'Report writing', 'Machine learning']},
    'derivatives_structuring_analyst': {
        'note': 'Few analyst-level structuring jobs exist; most "derivatives analyst" jobs are operations '
                '(confirmations and settlements).'},
    'ai_governance_analyst': {
        'supporting': ['OSFI guidelines (E-23, Basel III)', 'Responsible AI', 'Data governance', 'AI inventory',
                       'AI auditing', 'AI vendor risk', 'AI agent oversight', 'Report writing'],
        'note': 'Most postings are Manager or Senior Advisor level, combining AI, data governance and model risk.'},
    'personal_banking_advisor': {
        'title': 'Personal Banker / Banking Advisor',
        'certs': ['Mutual fund licence (IFIC or CSC)'], 'cap': 85,
        'note': 'Banks post this as "Personal Banker" or "Banking Advisor". The mutual fund licence is required, and '
                'it\'s a short course.'},
    'financial_advisor': {
        'title': 'Financial Planner / Advisor',
        'certs': ['Mutual fund licence (IFIC or CSC)', 'Planning designation (CFP, QAFP or PFP)'], 'cap': 70,
        'note': 'Banks now post this as "Financial Planner". In Ontario and Saskatchewan that title is protected.'},
    'credit_analyst': {
        'supporting': ['Report writing', 'Covenant monitoring', 'Bloomberg or Capital IQ', 'Stakeholder communication']},
    'fraud_analyst': {
        'supporting': ['Excel', 'SQL', 'Report writing', 'Client communication', 'AI and model risk basics'],
        'note': 'Two kinds of job: fraud operations (reviewing alerts and calling clients, no degree needed) and '
                'fraud analytics (SQL and statistics). Fraud tools now rely on AI models, so some employers post '
                '"Fraud and AI Risk Analyst" roles, and AI risk is a next step for fraud and AML staff.'},
    'internal_auditor': {
        'supporting': ['Excel', 'Data analytics (Tableau or Alteryx)', 'IFRS standards', 'COSO framework']},
    'accounts_payable': {
        'title': 'Accounts Payable Specialist',
        'core': ['Invoice processing', 'Three-way match', 'GL coding', 'Payment runs', 'Vendor reconciliation'],
        'supporting': ['ERP systems', 'Excel', 'Month-end accruals', 'Vendor inquiries'],
        'note': 'Payables only. Collections and customer invoicing are a separate job: Accounts Receivable.'},
    'payroll_specialist': {
        'core': ['Payroll processing', 'CPP/EI calculations', 'Source deductions and remittances',
                 'T4 and ROE preparation', 'Year-end reconciliation'],
        'supporting': ['Payroll software (Dayforce, ADP or Workday)', 'Excel', 'Benefits and pension deductions',
                       'Garnishments'],
        'note': 'PCP in progress is often accepted. PLP is the new name for the CPM designation; postings may say either.'},

    # Insurance & legal
    'underwriting_assistant': {
        'core': ['Policy processing', 'Data entry accuracy', 'Broker communication', 'Rating', 'Underwriting guidelines'],
        'supporting': ['Microsoft Office', 'Endorsements and renewals', 'Billing coordination'],
        'note': 'CIP courses are an asset; starting them shows commitment.'},
    'claims_adjuster': {
        'title': 'Claims Adjuster / Claims Advisor',
        'core': ['Claims investigation', 'Coverage analysis', 'Policy interpretation', 'Liability determination',
                 'Settlement negotiation'],
        'supporting': ['Xactimate', 'Guidewire ClaimCenter', 'Loss estimating', 'Fraud detection'],
        'note': 'Intact calls this "Claims Advisor". Insurers expect CIP courses completed or in progress, plus the '
                'provincial adjuster licence (Alberta Insurance Council in Alberta).'},
    'legal_assistant': {
        'core': ['Legal document preparation', 'Court filing', 'File management', 'Calendar and deadline management',
                 'Client intake'],
        'supporting': ['Legal research (CanLII)', 'Billing and time entry', 'E-filing', 'Dictation and transcription'],
        'note': 'Not a licensed job anywhere in Canada. A legal assistant diploma is the usual entry requirement.'},
    'paralegal': {
        'supporting': ['CanLII research', 'Citation formatting', 'Time tracking', 'Tribunal procedures'],
        'note': 'Only Ontario licenses paralegals. In Alberta and most provinces it\'s unregulated work under a '
                'lawyer; Ontario firms also call it "Law Clerk".'},
    'immigration_consultant': {
        'core': ['Immigration law knowledge', 'Express Entry and PNP applications', 'Case management',
                 'Client communication', 'Document preparation'],
        'supporting': ['IRCC online portal', 'Deadline tracking', 'Languages other than English', 'Research'],
        'note': 'Giving immigration advice for a fee needs the RCIC licence from the CICC (a federal rule). Without '
                'it, see Immigration Case Worker.'},

    # Technology
    'data_analyst': {
        'core': ['SQL (advanced)', 'Power BI or Tableau', 'Python', 'Domain expertise in target industry',
                 'Portfolio of projects'],
        'supporting': ['Excel', 'Data storytelling', 'dbt', 'A/B testing', GENAI],
        'note': 'Employers using dbt and Snowflake hire the advanced end of this work as "Analytics Engineer".'},
    'software_developer': {
        'certs': [], 'cap': 100,
        'core': ['Python or Java', 'Data structures and algorithms', 'System design', 'Git/version control',
                 'Cloud platform (AWS/Azure/GCP)'],
        'supporting': ['REST APIs', 'Code review', 'CI/CD', GENAI, 'SQL'],
        'note': 'Employers post this as "Software Engineer" or "Software Development Engineer (SDE)". No certificate '
                'was asked for; a degree or strong portfolio is.'},
    'it_support': {
        'certs': ['CompTIA A+ (preferred)', 'ITIL Foundation (preferred)'], 'cap': 85,
        'core': ['Microsoft 365', 'Windows OS', 'Troubleshooting', 'Active Directory',
                 'Ticketing systems (ServiceNow or Zendesk)'],
        'supporting': ['Customer service', 'PowerShell', 'ITIL', 'Networking', 'Backup and recovery']},
    'quality_analyst': {
        'certs': ['ISTQB Foundation (preferred)'], 'cap': 85,
        'core': ['Test automation', 'Selenium or Playwright', 'Test planning', 'API testing', 'Bug reporting'],
        'supporting': ['Manual testing', 'SQL basics', 'Jira', 'CI/CD', 'Cypress'],
        'note': 'Every posting sampled wanted automation; manual-only testing jobs are disappearing.'},
    'full_stack_developer': {
        'supporting': ['REST APIs', 'Git/version control', 'TypeScript', 'Next.js', 'Web accessibility (WCAG)'],
        'note': 'TypeScript is now the default. Bank full-stack roles often pair React with a Java (Spring Boot) back end.'},
    'mobile_developer': {
        'core': ['Swift or Kotlin', 'iOS or Android development', 'SwiftUI or Jetpack Compose', 'React Native',
                 'REST APIs'],
        'supporting': ['Git/version control', 'App store publishing', 'GraphQL', 'Flutter']},
    'devops_cloud': {
        'title': 'Cloud / DevOps / Platform Engineer',
        'supporting': ['Scripting (Bash or Python)', 'Monitoring and logging', 'GitOps (ArgoCD)', 'Networking', 'Helm'],
        'note': 'Three related jobs share this space: DevOps (pipelines), Platform Engineer (tools for developers) and '
                'Site Reliability Engineer (uptime and incidents).'},
    'data_engineer': {
        'supporting': ['Airflow', 'dbt', 'Databricks', 'Cloud platform (AWS/Azure/GCP)', 'Data modeling']},
    'data_scientist': {
        'supporting': ['Data visualization', 'A/B testing', 'Large language models (LLMs)',
                       'Retrieval-augmented generation (RAG)', 'Cloud platform (AWS/Azure/GCP)'],
        'note': 'GenAI (LLMs and RAG) is now part of the job at most employers, alongside classic statistics.'},
    'cybersecurity_analyst': {
        'supporting': ['Risk assessment', 'Scripting (Bash or Python)', 'Cloud platform (AWS/Azure/GCP)',
                       'Microsoft Sentinel', 'Threat intelligence'],
        'note': 'Government and consulting roles also need Reliability or Secret security clearance.'},
    'data_entry_clerk': {
        'note': 'The World Economic Forum lists data entry among the fastest-shrinking jobs. Use it as a stepping '
                'stone towards office administration, data quality or data analyst roles.'},
    'operations_analyst': {
        'core': ['Data analysis', 'Excel or Google Sheets', 'Power BI', 'Process improvement', 'KPI tracking'],
        'supporting': ['SQL basics', 'ERP systems', 'Lean Six Sigma', 'Root cause analysis', 'Workflow automation']},
    'product_owner': {
        'certs': ['Certified Scrum Product Owner (preferred)'], 'cap': 85,
        'note': 'Few jobs use this title; many employers hire the same work as "Product Manager".'},
    'product_manager': {
        'core': ['Product roadmap', 'User research', 'Product metrics', 'Stakeholder alignment', 'Agile/Scrum'],
        'supporting': ['Data analysis', 'Market research', 'Competitive analysis', 'Jira']},
    'project_coordinator': {
        'supporting': ['Budget tracking', 'Meeting facilitation', 'Documentation', 'SharePoint', 'Procore'],
        'note': 'Two kinds: IT and business projects, and construction (RFIs, submittals, change orders). Neither '
                'usually needs a certificate; CAPM is the entry one.'},
    'project_manager': {
        'supporting': ['Microsoft Project or Asana', 'Change management', 'Status reporting', 'Primavera P6',
                       'Contract administration'],
        'note': 'Not an entry role: most postings ask for 5 or more years. In engineering and construction, P.Eng. '
                'or Gold Seal also count.'},

    # AI & machine learning
    'ai_llm_developer': {
        'title': 'AI Engineer (LLM Applications)',
        'core': ['Python', 'Large language models (LLMs)', 'Retrieval-augmented generation (RAG)', 'AI agents',
                 'REST APIs'],
        'supporting': ['Vector databases', 'LangChain or LlamaIndex', 'LLM evaluation', 'Prompt engineering',
                       'Cloud platform (AWS/Azure/GCP)'],
        'note': 'Employers post this as "AI Engineer" or "Applied AI Engineer".'},
    'mlops_specialist': {
        'title': 'MLOps Engineer / ML Platform Engineer',
        'supporting': ['MLflow or Kubeflow', 'Cloud platform (AWS/Azure/GCP)', 'Linux',
                       'Infrastructure as code (Terraform)']},
    'ai_product_manager': {
        'supporting': ['Stakeholder alignment', 'Responsible AI', 'Jira', 'LLM evaluation', 'Prototyping'],
        'note': 'A senior role at AI companies: most postings ask for several years of product management.'},
    'ai_safety_researcher': {
        'note': 'Labs post this as Alignment, Interpretability or Safeguards research roles. A PhD or strong '
                'publication record is usually expected.'},
    'ai_evals_red_team': {
        'note': 'Two jobs share this name: frontier-model evaluations (research level) and product red-teaming '
                '(closer to security and trust & safety). Few employers hire for either.'},
    'ai_policy_analyst': {
        'note': '"Analyst" is the junior level; most openings are Public Policy or Government Affairs Manager.'},
    'trust_safety_specialist': {
        'note': 'Two kinds: platform safety (delivery and marketplace apps) and AI safeguards (AI labs). AI lab roles '
                'can involve disturbing content.'},
    'ai_trainer': {
        'core': ['Evaluating AI responses', 'Applying rubrics and guidelines', 'Writing and editing',
                 'Domain expertise in target industry', 'Data labelling'],
        'supporting': ['Prompt engineering', 'Fact-checking', 'Attention to detail', 'Research skills'],
        'note': 'Mostly contract work through online platforms, often part-time. Pay depends on your expertise.'},
    'ai_adoption_lead': {
        'title': 'AI Adoption & Enablement Lead',
        'certs': ['Prosci change management (preferred)'], 'cap': 85,
        'core': ['Change management', GENAI, 'Training delivery', 'Stakeholder communication', 'Adoption metrics'],
        'supporting': ['Workflow automation (Power Automate or Zapier)', 'Responsible AI', 'Communications planning',
                       'Workshop facilitation'],
        'note': 'Canadian employers mostly post this as "AI Enablement Lead". It\'s a change-management and '
                'communications job, not engineering.'},
    'ml_research_scientist': {
        'note': 'Vector Institute and Amii post applied versions as "Applied Machine Learning Scientist".'},

    # Customer success, UX, product, marketing
    'customer_success_manager': {
        'certs': [], 'cap': 100,
        'core': ['CRM software (Salesforce or HubSpot)', 'Relationship management', 'Health score tracking',
                 'Onboarding and adoption', 'Renewals and retention'],
        'supporting': ['Gainsight or ChurnZero', 'Quarterly business reviews', 'Churn metrics', 'SaaS knowledge',
                       'Account management']},
    'client_relations': {
        'note': 'Few postings use this exact title. Banks call it "Client Relationship Manager" (credit and lending); '
                'tech companies call it "Client Success Manager".'},
    'account_manager': {
        'supporting': ['Negotiation', 'Salesforce', 'Quarterly business reviews'],
        'note': 'Delivery and marketplace apps call this "Strategic Partner Manager".'},
    'ux_designer': {
        'core': ['Figma', 'Portfolio of 3-5 case studies', 'User research', 'Prototyping', 'Accessibility (WCAG)'],
        'supporting': ['Design systems', 'Wireframing', 'Usability testing', 'Stakeholder presentation']},
    'product_marketing_manager': {
        'supporting': ['Content creation', 'Analytics', 'HubSpot', 'Positioning and messaging']},
    'digital_marketing': {
        'certs': ['Google Ads or Meta Blueprint certification (preferred)'], 'cap': 85,
        'core': ['Google Ads', 'Meta Ads', 'Google Analytics (GA4)', 'SEO/SEM', 'Email marketing'],
        'supporting': ['Google Tag Manager', 'Conversion tracking', 'Looker Studio', 'HubSpot or Mailchimp', GENAI]},
    'content_strategist': {
        'core': ['Content planning', 'SEO writing', 'Editorial calendar', 'Content audits',
                 'AI search optimisation (GEO)'],
        'supporting': ['Analytics review', 'Brand voice', 'Ahrefs or Semrush', 'Google Search Console',
                       'CMS management'],
        'note': 'Most postings say "Content Marketing Strategist".'},
    'social_media_manager': {
        'supporting': ['Copywriting', 'Paid social', 'Hootsuite or Sprout Social', 'Social listening',
                       'Short-form video']},

    # HR, education, admin & government
    'hr_generalist': {
        'certs': ['CPHR (preferred)'], 'cap': 85,
        'core': ['Employee relations', 'Recruitment/ATS systems', 'Performance management', 'Canadian employment law',
                 'HRIS (Workday, BambooHR, or similar)'],
        'supporting': ['Compensation & benefits', 'Workplace investigations', 'Collective agreements',
                       'Diversity & inclusion'],
        'note': 'CPHR is preferred or "working towards" in most postings, not required.'},
    'training_coordinator': {
        'supporting': ['Presentation skills', 'Documentation', 'Scheduling', 'E-learning tools (Articulate)',
                       'Onboarding programs'],
        'note': 'Also posted as "Learning and Development Coordinator".'},
    'teacher_educator': {
        'title': 'Teacher (K-12)',
        'core': ['Lesson planning', 'Classroom management', 'Canadian curriculum standards', 'Student assessment',
                 'Differentiated instruction'],
        'supporting': ['Special education', 'Educational technology', 'Parent communication'],
        'certs': ['Alberta Teaching Certificate (or OCT in Ontario)'], 'cap': 70,
        'note': 'Schools also ask for a vulnerable-sector check. In job ads, "teacher educator" means university '
                'staff who train teachers, usually with a PhD.'},
    'research_assistant': {
        'supporting': ['Presentation', 'Ethics compliance', 'Reference management (Zotero)', 'Grant proposal support'],
        'note': 'Ranges from part-time student work to near-postdoctoral jobs, and is often a fixed term.'},
    'office_manager': {'supporting': ['HR support', 'Event coordination', 'SharePoint', 'Bookkeeping (QuickBooks)']},
    'executive_assistant': {
        'supporting': ['Meeting facilitation', 'Report preparation', 'Project support', 'AI productivity tools']},
    'grant_writer': {
        'note': 'Many roles are part-time or combined with communications or fundraising. A record of funding '
                'secured matters most.'},
    'policy_analyst': {
        'note': 'Federal jobs require Reliability security clearance (sometimes Secret), and many need English and French.'},
    'program_officer': {
        'core': ['Program delivery', 'Grants and contributions', 'Funding agreement monitoring', 'Eligibility assessment',
                 'Stakeholder communication'],
        'supporting': ['Program evaluation', 'Report writing', 'Budget tracking', 'Microsoft Office'],
        'note': 'In the federal government this means delivering grant and contribution programs. Reliability '
                'clearance is required.'},
    'monitoring_and_evaluation_officer': {
        'core': ['Monitoring and evaluation', 'Program evaluation', 'Indicator design',
                 'Data collection', 'Data analysis', 'Report writing'],
        'supporting': ['Results-based management', 'Logic models', 'Survey design',
                       'Microsoft Excel', 'Power BI', 'Funder reporting'],
        'note': 'Funders usually require monitoring and evaluation on grant-funded programs, so '
                'nonprofits, agencies and all levels of government post this role; the titles vary '
                'more than the work.'},

    # Projects, operations & supply chain
    'supply_chain_coordinator': {
        'supporting': ['Excel', 'SAP', 'Demand planning', 'Purchase orders', 'Negotiation'],
        'note': 'Loblaw and others post the same work as "Replenishment Analyst" or "Inventory Control Coordinator".'},
    'logistics_coordinator': {
        'supporting': ['Excel', 'Transportation management system (TMS)', 'Warehouse management system (WMS)',
                       'Incoterms', 'Negotiation']},
    'procurement_officer': {
        'supporting': ['Negotiation', 'Excel', 'SAP Ariba', 'Spend analysis'],
        'note': 'Also posted as "Purchasing Officer" or "Procurement Specialist".'},
    'safety_coordinator': {
        'certs': ['NCSO (Alberta Construction Safety Association), or in progress', 'CRSP or CRST (preferred)'],
        'cap': 85,
        'core': ['Safety regulations', 'Site inspections', 'Incident investigation', 'Hazard assessment',
                 'Training delivery'],
        'supporting': ['COR program', 'Documentation', 'Emergency response planning', 'Microsoft Office'],
        'note': 'Most postings are in construction and ask for NCSO; CRSP is the senior designation. Site roles '
                'need a driver\'s licence.'},
}


def apply_scan(job):
    """Update one role definition (a dict) in place from the scan."""
    scan = MARKET_SCAN.get(job['id']) or AUDIT_2026_10.get(job['id'])
    if not scan:
        return job
    if 'title' in scan:
        job['title'] = scan['title']
    if 'certs' in scan:
        job['missing_certifications'] = list(scan['certs'])
    if 'cap' in scan:
        job['max_score_without_cert'] = scan['cap']
    if 'core' in scan:
        job['core_skills'] = list(scan['core'])
    if 'supporting' in scan:
        job['supporting_skills'] = list(scan['supporting'])
    # Skip a note that is already there: the role dicts live in modules, so a second seed_jobs run in the
    # same process (the test suite) would otherwise add it again
    if scan.get('note') and scan['note'] not in job.get('terminology_gap', ''):
        gap = job.get('terminology_gap', '')
        # The base text may lack a closing full stop; add one so the two sentences don't run together
        if gap and not gap.rstrip().endswith(('.', '!', '?')):
            gap = gap.rstrip() + '.'
        job['terminology_gap'] = (gap + ' ' + scan['note']).strip()
    return job

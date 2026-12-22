from django.core.management.base import BaseCommand
from core.models import JobTitle
from core.jobs_lanes import LANE_JOBS, QUALIFY_JOBS
from core.jobs_audit_additions import AUDIT_NEW_JOBS, RETIRED_IDS
from core.jobs_comms_engagement import COMMS_JOBS
from core.jobs_risk_privacy import RISK_PRIVACY_JOBS
from core.jobs_member_paths import MEMBER_PATH_JOBS
from core.market_scan import apply_scan
from core.role_summaries import ROLE_INFO


ENGINEER_TITLE_NOTE = ('In Alberta, Ontario and Quebec, the title "engineer" can require a provincial '
                       'engineering licence (APEGA, PEO, OIQ), so many employers post these roles without it.')
SOFTWARE_TITLE_NOTE = '"Software Engineer" abroad is usually posted as "Software Developer" in Canada. ' + ENGINEER_TITLE_NOTE
FINANCIAL_ENGINEER_NOTE = ('"Financial Engineer" is rarely a job title in Canada. Financial engineering and '
                           'MFE graduates are usually hired as Quantitative Analyst, Quantitative Developer, '
                           'Model Validation Analyst or Derivatives / Structuring Analyst.')
AI_SAFETY_NOTE = ('AI safety is a small, fast-growing field. Most roles sit in AI labs, research institutes '
                  '(Mila, Vector Institute, Amii), government AI safety institutes and non-profits, and many are '
                  'in the US or remote.')
PUBLIC_SECTOR_NOTE = ('The federal public service gives preference to Canadian citizens in external hiring, and many '
                      'federal roles are bilingual. Look for "English essential" postings, and apply to provincial '
                      'and city roles too, which usually only need the right to work in Canada.')


class Command(BaseCommand):
    help = 'Seed the database with job titles from the product brief'

    def handle(self, *args, **options):
        JOBS = [
            {'id': 'aml_analyst', 'sector': 'finance', 'title': 'AML Analyst', 'tier': 3,
             'core_skills': ['Transaction monitoring', 'KYC/KYB', 'Risk assessment', 'FINTRAC knowledge', 'Case management'],
             'supporting_skills': ['Excel', 'Report writing', 'Stakeholder communication'],
             'missing_certifications': ['CAMS'],
             'terminology_gap': '"Compliance Officer" or "MLRO" abroad = entry-level "AML Analyst" in Canada',
             'recommended_actions': ['Free FINTRAC online course', 'Interview prep', 'CAMS certification (helps, not required at analyst level)'],
             'max_score_without_cert': 70},
            {'id': 'financial_analyst', 'sector': 'finance', 'title': 'Financial / Accounting Analyst', 'tier': 2,
             'core_skills': ['Financial reporting', 'IFRS standards', 'Excel (advanced)', 'Variance analysis', 'CPA enrollment'],
             'supporting_skills': ['Power BI', 'SAP or JD Edwards', 'Stakeholder communication'],
             'missing_certifications': ['CPA designation'],
             'terminology_gap': '"Accountant" in Nigeria = "Financial Analyst" or "Accounting Associate" in Canada',
             'recommended_actions': ['CPA enrollment (ICAN MOU if applicable)', 'Power BI (free Microsoft cert)', 'IFRS basics'],
             'max_score_without_cert': 70},
            {'id': 'business_analyst', 'sector': 'finance', 'title': 'Business Analyst', 'tier': 3,
             'core_skills': ['Requirements gathering', 'Process documentation', 'Agile/Scrum', 'Jira', 'Stakeholder management'],
             'supporting_skills': ['SQL basics', 'Excel', 'Report writing', 'Business process mapping (BPMN or Visio)',
                                   'User acceptance testing (UAT)'],
             # Canadian bank and government BA postings list CBAP/ECBA and Scrum as assets, not musts
             'missing_certifications': ['CBAP or CCBA or ECBA (preferred)', 'Scrum certification (preferred)'],
             'terminology_gap': '"Systems Analyst" abroad = "Business Analyst" in Canada. BA roles in IT teams are '
                                'often posted as "Business Systems Analyst" or "IT Business Analyst".',
             'recommended_actions': ['IIBA ECBA (entry) or CBAP (experienced)', 'Free Jira training (Atlassian)',
                                     'SQL on Kaggle', 'Write up one requirements-to-UAT case study from past work'],
             'max_score_without_cert': 85},
            {'id': 'data_analyst', 'sector': 'technology', 'title': 'Data Analyst', 'tier': 3,
             'core_skills': ['SQL (advanced)', 'Power BI or Tableau', 'Domain expertise in target industry', 'Portfolio of projects'],
             'supporting_skills': ['Python', 'Excel', 'Data storytelling'],
             'missing_certifications': [],
             'recommended_actions': ['Google Data Analytics Certificate', 'Power BI (free)', 'SQL on Kaggle', 'Domain-specific portfolio project'],
             'max_score_without_cert': 100,
             'special_warning': 'This role has a low barrier to entry on paper but is one of the hardest to land without domain expertise. We recommend targeting analyst roles within your existing industry first.'},
            {'id': 'software_developer', 'sector': 'technology', 'title': 'Software Developer', 'tier': 1,
             'core_skills': ['Python or Java', 'Cloud platform (AWS/Azure/GCP)', 'Git/version control', 'Agile'],
             'supporting_skills': ['REST APIs', 'Code review', 'Open source contributions'],
             'missing_certifications': ['AWS or Azure certification (preferred)'],
             'terminology_gap': SOFTWARE_TITLE_NOTE,
             'recommended_actions': ['AWS or Azure free cert', 'GitHub portfolio', 'Open source contributions'],
             'max_score_without_cert': 70},
            {'id': 'it_support', 'sector': 'technology', 'title': 'IT Support / Desktop Analyst', 'tier': 1,
             'core_skills': ['Windows OS', 'Microsoft 365', 'Ticketing systems (ServiceNow or Zendesk)', 'ITIL'],
             'supporting_skills': ['Active Directory', 'Customer service', 'Troubleshooting'],
             'missing_certifications': ['CompTIA A+', 'ITIL Foundation'],
             'recommended_actions': ['CompTIA A+', 'ITIL Foundation', 'Microsoft 365 Fundamentals (free)'],
             'max_score_without_cert': 70},
            {'id': 'ux_designer', 'sector': 'ux_ui', 'title': 'UX Designer / Product Designer', 'tier': 3,
             'core_skills': ['Figma', 'Portfolio of 3-5 case studies', 'User research', 'Acceptance criteria writing'],
             'supporting_skills': ['Design thinking', 'Wireframing', 'Stakeholder presentation'],
             'missing_certifications': [],
             'terminology_gap': '"Graphics Designer" is not "UX Designer" in Canada',
             'recommended_actions': ['Build Figma portfolio', 'Write case studies', 'Active LinkedIn', 'Portfolio review through BCN community'],
             'max_score_without_cert': 100},
            {'id': 'customer_success_manager', 'sector': 'customer_success', 'title': 'Customer Success Manager', 'tier': 3,
             'core_skills': ['CRM software (Salesforce or HubSpot)', 'Relationship management', 'Churn metrics', 'Health score tracking', 'SaaS knowledge'],
             'supporting_skills': ['Account management', 'Retention strategy', 'Client communication'],
             'missing_certifications': ['Salesforce Trailhead certification'],
             'terminology_gap': '"Client Relationship Manager" abroad = "Customer Success Manager" in Canada',
             'recommended_actions': ['Salesforce free Trailhead cert', 'HubSpot CRM course (free)', 'Target referrals over cold applications'],
             'max_score_without_cert': 70},
            {'id': 'mechanical_civil_engineer', 'sector': 'engineering', 'title': 'Mechanical / Civil Engineer', 'tier': 2,
             'core_skills': ['P.Eng designation (Engineers Canada)', 'Canadian building codes', 'Provincial regulatory standards'],
             'supporting_skills': ['AutoCAD', 'Project management', 'Technical writing'],
             'missing_certifications': ['P.Eng designation'],
             'recommended_actions': ['WES credential assessment', 'EIT registration', 'APEGA or provincial engineering association membership'],
             'max_score_without_cert': 70},
            {'id': 'teacher_educator', 'sector': 'education', 'title': 'Teacher / Educator', 'tier': 2,
             'core_skills': ['Provincial teaching certification (OCT/ATA)', 'Canadian curriculum standards', 'Classroom management'],
             'supporting_skills': ['ECE certification', 'Special education', 'Educational technology'],
             'missing_certifications': ['Provincial teaching certification'],
             'recommended_actions': ['WES credential assessment', 'Provincial teaching cert application', 'Substitute teaching as entry point'],
             'max_score_without_cert': 70},
            {'id': 'legal_assistant', 'sector': 'legal', 'title': 'Legal Assistant / Paralegal', 'tier': 2,
             'core_skills': ['Legal research (CanLII)', 'McGill Guide citation format', 'Document preparation', 'Client intake'],
             'supporting_skills': ['Case management software', 'Billing and trust accounting', 'E-filing'],
             'missing_certifications': ['NCA assessment, if you were a lawyer (preferred)',
                                        'Paralegal licence, Ontario only (preferred)'],
             'terminology_gap': 'Legal assistants don\'t need a licence. Only Ontario requires a paralegal licence; in Alberta '
                                'and most provinces they work under a lawyer\'s supervision without one. Lawyers '
                                'trained abroad often work here while completing the NCA assessment.',
             'recommended_actions': ['CanLII training (free)', 'If you were a lawyer, start your NCA assessment',
                                     'In Ontario only: Law Society of Ontario paralegal licence'],
             'max_score_without_cert': 85},
            {'id': 'hr_generalist', 'sector': 'human_resources', 'title': 'HR Generalist', 'tier': 3,
             'core_skills': ['HRIS (Workday, BambooHR, or similar)', 'Canadian employment law', 'Recruitment/ATS systems', 'Compensation & benefits'],
             'supporting_skills': ['Employee relations', 'Performance management', 'Diversity & inclusion'],
             'missing_certifications': ['CPHR (Certified Professional in Human Resources)'],
             'terminology_gap': '"HR Manager" abroad may map to "HR Coordinator" or "HR Generalist" in Canada',
             'recommended_actions': ['CPHR certification pathway', 'Learn your provincial employment standards', 'Gain ATS/HRIS experience'],
             'max_score_without_cert': 70},
            {'id': 'digital_marketing', 'sector': 'marketing', 'title': 'Digital Marketing Specialist', 'tier': 3,
             'core_skills': ['Google Ads', 'Meta Ads', 'SEO/SEM', 'Google Analytics', 'Email marketing'],
             'supporting_skills': ['Content strategy', 'Social media management', 'Copywriting'],
             'missing_certifications': ['Google Ads certification', 'HubSpot Inbound'],
             'recommended_actions': ['Google Ads certification (free)', 'HubSpot certifications (free)', 'Build portfolio with measurable results'],
             'max_score_without_cert': 70},

            # ── Additional titles for more matches ──
            {'id': 'project_coordinator', 'sector': 'technology', 'title': 'Project Coordinator', 'tier': 3,
             'core_skills': ['Project scheduling', 'Stakeholder communication', 'Risk tracking', 'Microsoft Project or Asana', 'Status reporting'],
             'supporting_skills': ['Budget tracking', 'Meeting facilitation', 'Documentation'],
             'missing_certifications': [],
             'recommended_actions': ['Google Project Management Certificate (free)', 'Learn Asana or Monday.com', 'Build cross-functional coordination examples'],
             'max_score_without_cert': 100},

            {'id': 'operations_analyst', 'sector': 'technology', 'title': 'Operations Analyst', 'tier': 3,
             'core_skills': ['Process improvement', 'Data analysis', 'Excel or Google Sheets', 'KPI tracking', 'Documentation'],
             'supporting_skills': ['SQL basics', 'Power BI', 'Workflow automation'],
             'missing_certifications': [],
             'recommended_actions': ['Lean Six Sigma Yellow Belt (free)', 'Excel advanced functions', 'Google Data Analytics Certificate'],
             'max_score_without_cert': 100},

            {'id': 'compliance_officer', 'sector': 'finance', 'title': 'Compliance Officer', 'tier': 2,
             'core_skills': ['Regulatory compliance', 'Risk assessment', 'Policy development', 'Audit support', 'Documentation'],
             'supporting_skills': ['Stakeholder communication', 'Training delivery', 'Excel'],
             'missing_certifications': ['CAMS or CRCM'],
             'recommended_actions': ['CAMS certification', 'FINTRAC online course', 'Canadian regulatory framework review'],
             'max_score_without_cert': 70},

            {'id': 'accounts_payable', 'sector': 'finance', 'title': 'Accounts Payable / Receivable Specialist', 'tier': 3,
             'core_skills': ['Invoice processing', 'Reconciliation', 'Excel', 'ERP systems', 'Attention to detail'],
             'supporting_skills': ['Communication', 'Time management', 'Problem solving'],
             'missing_certifications': [],
             'recommended_actions': ['QuickBooks certification (free)', 'Excel advanced', 'SAP basics'],
             'max_score_without_cert': 100},

            {'id': 'office_manager', 'sector': 'human_resources', 'title': 'Office Manager', 'tier': 3,
             'core_skills': ['Administrative management', 'Scheduling', 'Vendor management', 'Budget tracking', 'Microsoft Office'],
             'supporting_skills': ['HR support', 'Event coordination', 'Travel booking'],
             'missing_certifications': [],
             'recommended_actions': ['Microsoft Office Specialist cert', 'Notary public (if applicable)', 'Google Workspace proficiency'],
             'max_score_without_cert': 100},

            {'id': 'client_relations', 'sector': 'customer_success', 'title': 'Client Relations Manager', 'tier': 3,
             'core_skills': ['Client communication', 'Relationship building', 'Issue resolution', 'Account management', 'CRM software'],
             'supporting_skills': ['Reporting', 'Cross-functional collaboration', 'Presentation skills'],
             'missing_certifications': [],
             'recommended_actions': ['HubSpot CRM certification (free)', 'Salesforce Trailhead (free)', 'Build client retention examples'],
             'max_score_without_cert': 100},

            {'id': 'quality_analyst', 'sector': 'technology', 'title': 'Quality Assurance Analyst', 'tier': 2,
             'core_skills': ['Test planning', 'Bug reporting', 'Manual testing', 'Jira', 'Attention to detail'],
             'supporting_skills': ['SQL basics', 'API testing', 'Documentation'],
             'missing_certifications': ['ISTQB Foundation'],
             'recommended_actions': ['ISTQB Foundation cert', 'Selenium basics', 'Jira training (Atlassian free)'],
             'max_score_without_cert': 70},

            {'id': 'content_strategist', 'sector': 'marketing', 'title': 'Content Strategist', 'tier': 3,
             'core_skills': ['Content planning', 'SEO writing', 'Editorial calendar', 'Analytics review', 'Brand voice'],
             'supporting_skills': ['Social media', 'Email marketing', 'CMS management'],
             'missing_certifications': [],
             'recommended_actions': ['HubSpot Content Marketing cert (free)', 'Google Analytics cert', 'Build a content portfolio'],
             'max_score_without_cert': 100},

            {'id': 'executive_assistant', 'sector': 'human_resources', 'title': 'Executive Assistant', 'tier': 3,
             'core_skills': ['Calendar management', 'Travel coordination', 'Microsoft Office', 'Confidentiality', 'Communication'],
             'supporting_skills': ['Meeting facilitation', 'Report preparation', 'Project support'],
             'missing_certifications': [],
             'recommended_actions': ['Microsoft Office Specialist cert', 'Notary public (if applicable)', 'Executive presence training'],
             'max_score_without_cert': 100},

            {'id': 'product_owner', 'sector': 'technology', 'title': 'Product Owner', 'tier': 2,
             'core_skills': ['Agile/Scrum', 'User story writing', 'Backlog management', 'Stakeholder alignment', 'Jira'],
             'supporting_skills': ['Market research', 'Data analysis', 'Competitive analysis'],
             'missing_certifications': ['Certified Scrum Product Owner'],
             'recommended_actions': ['CSPO certification', 'Learn Jira backlog management', 'Build product case studies'],
             'max_score_without_cert': 70},

            # Job digest check (2026-10-24): generic Product Manager was the biggest repeatable gap.
            {'id': 'product_manager', 'sector': 'technology', 'title': 'Product Manager', 'tier': 2,
             'core_skills': ['Product roadmap', 'User research', 'Product metrics', 'Stakeholder alignment', 'Agile/Scrum'],
             'supporting_skills': ['Data analysis', 'Market research', 'Competitive analysis', 'Jira'],
             'missing_certifications': [],
             'terminology_gap': '"Product Manager" abroad is often matched to "Product Owner" in Canada, but they are '
                                'different jobs: the Product Manager owns the roadmap and business case, the Product '
                                'Owner owns the backlog.',
             'recommended_actions': ['Build one product case study with success metrics', 'Learn a roadmap tool',
                                     'Practise interview stories about trading off stakeholder priorities'],
             'max_score_without_cert': 100},

            {'id': 'training_coordinator', 'sector': 'education', 'title': 'Training Coordinator', 'tier': 3,
             'core_skills': ['Training needs assessment', 'Program development', 'Facilitation', 'Evaluation', 'LMS platforms'],
             'supporting_skills': ['Presentation skills', 'Documentation', 'Scheduling'],
             'missing_certifications': [],
             'recommended_actions': ['ATD certification', 'Learn common LMS platforms', 'Build training portfolio'],
             'max_score_without_cert': 100},

            {'id': 'grant_writer', 'sector': 'marketing', 'title': 'Grant Writer / Proposal Specialist', 'tier': 3,
             'core_skills': ['Grant research', 'Proposal writing', 'Budget development', 'Deadline management', 'Stakeholder communication'],
             'supporting_skills': ['Research skills', 'Persuasive writing', 'Database management'],
             'missing_certifications': [],
             'recommended_actions': ['Grant Professionals Association cert', 'Build proposal writing portfolio', 'Learn Grants.gov'],
             'max_score_without_cert': 100},

            {'id': 'immigration_consultant', 'sector': 'legal', 'title': 'Immigration Consultant', 'tier': 2,
             'core_skills': ['Immigration law knowledge', 'Case management', 'Client communication', 'Document preparation', 'Regulatory compliance'],
             'supporting_skills': ['Research', 'Deadline tracking', 'Multilingual advantage'],
             'missing_certifications': ['RCIC licence (CICC)'],
             'recommended_actions': ['CICC registration', 'Immigration law courses', 'Supervised practice hours'],
             'max_score_without_cert': 70},

            {'id': 'supply_chain_coordinator', 'sector': 'supply_chain', 'title': 'Supply Chain Coordinator', 'tier': 3,
             'core_skills': ['Inventory management', 'Order processing', 'Vendor communication', 'ERP systems', 'Logistics coordination'],
             'supporting_skills': ['Excel', 'Problem solving', 'Negotiation'],
             'missing_certifications': [],
             'recommended_actions': ['APICS CSCP basics', 'Excel advanced', 'SAP or Oracle basics'],
             'max_score_without_cert': 100},

            {'id': 'underwriting_assistant', 'sector': 'insurance_accounting', 'title': 'Underwriting Assistant', 'tier': 3,
             'core_skills': ['Risk assessment basics', 'Data entry accuracy', 'Policy documentation', 'Excel', 'Communication'],
             'supporting_skills': ['Attention to detail', 'Time management', 'Problem solving'],
             'missing_certifications': [],
             'recommended_actions': ['CIP course C11: Principles and Practice of Insurance (Insurance Institute of Canada)', 'Excel advanced', 'Learn insurance terminology'],
             'max_score_without_cert': 100},

            {'id': 'product_marketing_manager', 'sector': 'product_marketing', 'title': 'Product Marketing Manager', 'tier': 2,
             'core_skills': ['Go-to-market strategy', 'Competitive analysis', 'Sales enablement', 'Customer messaging', 'Launch planning'],
             'supporting_skills': ['Content creation', 'Analytics', 'Cross-functional leadership'],
             'missing_certifications': [],
             'recommended_actions': ['Pragmatic Institute certification', 'Build go-to-market portfolio', 'Learn product analytics tools'],
             'max_score_without_cert': 70},

            {'id': 'research_analyst', 'sector': 'finance', 'title': 'Research Analyst', 'tier': 2,
             'core_skills': ['Financial analysis', 'Market research', 'Data modeling', 'Excel advanced', 'Report writing'],
             'supporting_skills': ['Bloomberg terminal', 'Power BI', 'Presentation skills'],
             'missing_certifications': ['CFA Level 1 (preferred)'],
             'recommended_actions': ['CFA Level 1 study', 'Bloomberg Market Concepts (free)', 'Excel financial modeling'],
             'max_score_without_cert': 70},

            {'id': 'paralegal', 'sector': 'legal', 'title': 'Paralegal', 'tier': 2,
             'core_skills': ['Legal research', 'Document drafting', 'Case management', 'Court filing', 'Client communication'],
             'supporting_skills': ['CanLII research', 'Citation formatting', 'Time tracking'],
             'missing_certifications': ['Paralegal licence, Ontario only (preferred)'],
             'terminology_gap': 'Only Ontario requires a paralegal licence. In Alberta and most provinces, paralegals work under a '
                                'lawyer\'s supervision without a licence.',
             'recommended_actions': ['CanLII training (free)', 'NCA assessment (if you were a lawyer)',
                                     'In Ontario only: Law Society of Ontario paralegal licence'],
             'max_score_without_cert': 85},

            {'id': 'data_entry_clerk', 'sector': 'technology', 'title': 'Data Entry / Administrative Assistant', 'tier': 3,
             'core_skills': ['Data entry accuracy', 'Microsoft Office', 'Filing systems', 'Attention to detail', 'Communication'],
             'supporting_skills': ['Excel', 'Google Workspace', 'Multitasking'],
             'missing_certifications': [],
             'recommended_actions': ['Typing speed improvement', 'Microsoft Office Specialist cert', 'Google Workspace proficiency'],
             'max_score_without_cert': 100},

            {'id': 'claims_adjuster', 'sector': 'insurance_accounting', 'title': 'Claims Adjuster', 'tier': 2,
             'core_skills': ['Claims investigation', 'Policy interpretation', 'Negotiation', 'Documentation', 'Communication'],
             'supporting_skills': ['Excel', 'Time management', 'Problem solving'],
             'missing_certifications': ['Provincial insurance licence'],
             'recommended_actions': ['Provincial insurance licence exam', 'CIP courses C11 and C110: Essentials of Loss Adjusting (Insurance Institute of Canada)', 'Claims management software training'],
             'max_score_without_cert': 70},

            {'id': 'logistics_coordinator', 'sector': 'supply_chain', 'title': 'Logistics Coordinator', 'tier': 3,
             'core_skills': ['Shipment tracking', 'Carrier coordination', 'Customs documentation', 'ERP systems', 'Communication'],
             'supporting_skills': ['Excel', 'Problem solving', 'Negotiation'],
             'missing_certifications': [],
             'recommended_actions': ['CITT certification basics', 'Customs brokerage basics', 'SAP or Oracle training'],
             'max_score_without_cert': 100},

            {'id': 'social_media_manager', 'sector': 'marketing', 'title': 'Social Media Manager', 'tier': 3,
             'core_skills': ['Social media strategy', 'Content creation', 'Analytics', 'Community management', 'Platform expertise'],
             'supporting_skills': ['Copywriting', 'Graphic design basics', 'Paid social'],
             'missing_certifications': [],
             'recommended_actions': ['Meta Blueprint certification (free)', 'Hootsuite certification', 'Build social media portfolio'],
             'max_score_without_cert': 100},

            {'id': 'payroll_specialist', 'sector': 'finance', 'title': 'Payroll Specialist', 'tier': 3,
             'core_skills': ['Payroll processing', 'CPP/EI calculations', 'T4 preparation', 'Excel', 'Attention to detail'],
             'supporting_skills': ['Payroll software', 'Communication', 'Deadline management'],
             'missing_certifications': ['PCP (Payroll Compliance Practitioner)'],
             'recommended_actions': ['PCP designation (National Payroll Institute)', 'Learn ADP or Ceridian', 'Canadian payroll legislation'],
             'max_score_without_cert': 100},

            {'id': 'account_manager', 'sector': 'customer_success', 'title': 'Account Manager', 'tier': 3,
             'core_skills': ['Client relationship management', 'Upselling', 'Contract renewal', 'CRM software', 'Communication'],
             'supporting_skills': ['Reporting', 'Negotiation', 'Presentation skills'],
             'missing_certifications': [],
             'recommended_actions': ['Salesforce Trailhead (free)', 'HubSpot Sales cert (free)', 'Build retention rate examples'],
             'max_score_without_cert': 100},

            {'id': 'safety_coordinator', 'sector': 'engineering', 'title': 'Health & Safety Coordinator', 'tier': 3,
             'core_skills': ['Safety regulations', 'Incident reporting', 'Risk assessment', 'Training delivery', 'Documentation'],
             'supporting_skills': ['Communication', 'Auditing', 'Microsoft Office'],
             'missing_certifications': ['CRSP or CRST (preferred)'],
             'recommended_actions': ['CRSP or CRST pathway', 'OHS fundamentals', 'First aid certification'],
             'max_score_without_cert': 100},

            {'id': 'research_assistant', 'sector': 'education', 'title': 'Research Assistant', 'tier': 3,
             'core_skills': ['Research methodology', 'Data collection', 'Literature review', 'Academic writing', 'SPSS or R basics'],
             'supporting_skills': ['Presentation', 'Time management', 'Ethics compliance'],
             'missing_certifications': [],
             'recommended_actions': ['Research ethics certification', 'SPSS or R basics', 'Academic writing workshop'],
             'max_score_without_cert': 100},

            # Software development (added 2026-10-21 after beta feedback: no dev roles to match)
            {'id': 'full_stack_developer', 'sector': 'technology', 'title': 'Full-Stack / Web Developer', 'tier': 3,
             'core_skills': ['JavaScript or TypeScript', 'React or Angular', 'Node.js', 'HTML/CSS', 'SQL'],
             'supporting_skills': ['REST APIs', 'Git/version control', 'Web accessibility (WCAG)'],
             'missing_certifications': [],
             'terminology_gap': SOFTWARE_TITLE_NOTE,
             'recommended_actions': ['Deployed portfolio project with a public GitHub repo',
                                     'Learn WCAG accessibility basics (Canadian public-sector sites must meet them)',
                                     'Practise technical interviews (data structures and system design)'],
             'max_score_without_cert': 100},

            {'id': 'mobile_developer', 'sector': 'technology', 'title': 'Mobile Developer (iOS / Android)', 'tier': 3,
             'core_skills': ['Swift or Kotlin', 'iOS or Android development', 'Mobile UI development', 'REST APIs'],
             'supporting_skills': ['Flutter or React Native', 'Git/version control', 'App store publishing'],
             'missing_certifications': [],
             'terminology_gap': SOFTWARE_TITLE_NOTE,
             'recommended_actions': ['Publish an app to the App Store or Google Play', 'GitHub portfolio',
                                     'Practise technical interviews'],
             'max_score_without_cert': 100},

            {'id': 'devops_cloud', 'sector': 'technology', 'title': 'Cloud / DevOps Specialist', 'tier': 1,
             'core_skills': ['Cloud platform (AWS/Azure/GCP)', 'CI/CD pipelines', 'Docker/Kubernetes',
                             'Infrastructure as code (Terraform)', 'Linux'],
             'supporting_skills': ['Scripting (Bash or Python)', 'Monitoring and logging', 'Networking'],
             'missing_certifications': ['AWS, Azure or Google Cloud certification (preferred)'],
             'terminology_gap': '"DevOps Engineer", "Cloud Engineer" and "Site Reliability Engineer" abroad '
                                'are often posted as "Cloud Specialist", "DevOps Specialist" or "Cloud '
                                'Administrator" in Canada. ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['AWS Solutions Architect Associate, Azure Administrator (AZ-104) or Google '
                                     'Associate Cloud Engineer', 'Terraform Associate', 'Home lab on a free cloud tier'],
             'max_score_without_cert': 85},

            {'id': 'data_engineer', 'sector': 'technology', 'title': 'Data Engineer / ETL Developer', 'tier': 3,
             'core_skills': ['SQL (advanced)', 'Python', 'ETL pipelines',
                             'Data warehousing (Snowflake or Redshift or BigQuery)', 'Apache Spark'],
             'supporting_skills': ['Airflow', 'Cloud platform (AWS/Azure/GCP)', 'Data modeling'],
             'missing_certifications': [],
             'terminology_gap': ENGINEER_TITLE_NOTE,
             'recommended_actions': ['End-to-end pipeline portfolio project', 'Databricks or Snowflake free training',
                                     'Cloud data certification (e.g. Azure Data Engineer Associate)'],
             'max_score_without_cert': 100},

            {'id': 'data_scientist', 'sector': 'technology', 'title': 'Data Scientist / Machine Learning Developer', 'tier': 3,
             'core_skills': ['Python', 'Machine learning', 'Statistical modeling', 'SQL',
                             'ML frameworks (scikit-learn or TensorFlow or PyTorch)'],
             'supporting_skills': ['Data visualization', 'A/B testing', 'Cloud platform (AWS/Azure/GCP)'],
             'missing_certifications': [],
             'terminology_gap': '"Machine Learning Engineer" abroad is often posted as "Machine Learning '
                                'Developer" or "Data Scientist" in Canada. ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['Kaggle or open-data portfolio with written results',
                                     'Show one model taken to production', 'Domain-specific project in your past industry'],
             'max_score_without_cert': 100},

            # Quantitative finance and financial engineering (added 2026-10-21)
            {'id': 'quant_analyst', 'sector': 'finance', 'title': 'Quantitative Analyst', 'tier': 2,
             'core_skills': ['Derivatives pricing', 'Stochastic calculus', 'Python or C++',
                             'Statistical modeling', 'Time series analysis'],
             'supporting_skills': ['Monte Carlo simulation', 'SQL', 'Bloomberg terminal'],
             'missing_certifications': ['CFA or FRM (preferred)'],
             'terminology_gap': FINANCIAL_ENGINEER_NOTE,
             'recommended_actions': ['FRM Part I (GARP) or CFA Level 1',
                                     'Pricing or backtesting project in Python on GitHub',
                                     'Bloomberg Market Concepts (free)'],
             'max_score_without_cert': 85},

            {'id': 'quant_developer', 'sector': 'finance', 'title': 'Quantitative Developer', 'tier': 3,
             'core_skills': ['C++', 'Python', 'Algorithms and data structures', 'Financial instruments', 'Linux'],
             'supporting_skills': ['SQL', 'Git/version control', 'Multithreading'],
             'missing_certifications': [],
             'terminology_gap': FINANCIAL_ENGINEER_NOTE,
             'recommended_actions': ['Pricing library or trading-system project on GitHub',
                                     'Practise C++ and algorithm interviews',
                                     'Canadian Securities Course (CSC) for markets background'],
             'max_score_without_cert': 100},

            {'id': 'model_validation_analyst', 'sector': 'finance',
             'title': 'Model Validation / Quantitative Risk Analyst', 'tier': 2,
             'core_skills': ['Model validation', 'Market risk (VaR)', 'Credit risk modeling',
                             'Statistical modeling', 'Python or R'],
             'supporting_skills': ['SQL', 'OSFI guidelines (E-23, Basel III)', 'Report writing'],
             'missing_certifications': ['FRM or PRM (preferred)'],
             'terminology_gap': '"Risk Analyst" or "Risk Officer" in a Nigerian bank doing model or Basel work '
                                'is closest to "Model Validation Analyst" or "Market / Credit Risk Analyst" in '
                                'Canada. Canadian banks follow OSFI Guideline E-23 (model risk).',
             'recommended_actions': ['FRM Part I (GARP) or PRM', 'Read OSFI Guideline E-23 (free)',
                                     'Write up a model validation report on a public model'],
             'max_score_without_cert': 85},

            {'id': 'derivatives_structuring_analyst', 'sector': 'finance',
             'title': 'Derivatives / Structuring Analyst', 'tier': 2,
             'core_skills': ['Derivatives pricing', 'Structured products', 'Hedging strategies',
                             'Excel (advanced)', 'Python or VBA'],
             'supporting_skills': ['Bloomberg terminal', 'Risk analysis', 'Client presentations'],
             'missing_certifications': ['CFA (preferred)'],
             'terminology_gap': FINANCIAL_ENGINEER_NOTE,
             'recommended_actions': ['CFA Level 1', 'Canadian Securities Course (CSC)',
                                     'Bloomberg Market Concepts (free)'],
             'max_score_without_cert': 85},

            # Roles common at Canadian banks, governments and cities (added 2026-10-21 after a Business
            # Analyst got one weak match). Drawn from NOC / Job Bank profiles and public postings at the
            # big banks, the Government of Canada, provinces and large cities; skills are paraphrased.
            {'id': 'business_systems_analyst', 'sector': 'technology',
             'title': 'Business Systems Analyst / IT Business Analyst', 'tier': 3,
             'core_skills': ['Requirements gathering', 'Business process mapping (BPMN or Visio)',
                             'User acceptance testing (UAT)', 'SQL', 'Solution design'],
             'supporting_skills': ['Jira', 'Agile/Scrum', 'Data analysis'],
             'missing_certifications': ['CBAP or CCBA or ECBA (preferred)'],
             'terminology_gap': 'NOC 21221 (business systems specialists). Banks post it as "Business Systems '
                                'Analyst"; the Government of Canada hires it in the IT group (IT-02/IT-03) as '
                                '"IT Business Analyst".',
             'recommended_actions': ['IIBA ECBA or CBAP', 'SQL on Kaggle',
                                     'Show one project where you took requirements through UAT to go-live'],
             'max_score_without_cert': 85},

            {'id': 'project_manager', 'sector': 'technology', 'title': 'Project Manager', 'tier': 2,
             'core_skills': ['Project planning', 'Budget management', 'Risk management', 'Stakeholder management',
                             'Agile or Waterfall delivery'],
             'supporting_skills': ['Microsoft Project or Asana', 'Change management', 'Status reporting'],
             'missing_certifications': ['PMP (preferred)'],
             'terminology_gap': '"Project Manager" at Canadian banks, governments and cities usually asks for '
                                'PMP as an asset. Without Canadian experience, "Project Coordinator" is a common '
                                'first step.',
             'recommended_actions': ['PMP (or CAPM if you are short of PMP hours)', 'Learn MS Project or Smartsheet',
                                     'Quantify past projects (budget, team size, timeline)'],
             'max_score_without_cert': 85},

            {'id': 'cybersecurity_analyst', 'sector': 'technology', 'title': 'Cybersecurity Analyst', 'tier': 1,
             'core_skills': ['Security monitoring (SIEM)', 'Incident response', 'Vulnerability management',
                             'Network security', 'Identity and access management (IAM)'],
             'supporting_skills': ['Risk assessment', 'Scripting (Bash or Python)', 'Cloud platform (AWS/Azure/GCP)'],
             'missing_certifications': ['CompTIA Security+ or CISSP (preferred)'],
             'terminology_gap': '"Information Security Officer" abroad is often "Cybersecurity Analyst" or "IT '
                                'Security Analyst" in Canada.',
             'recommended_actions': ['CompTIA Security+', 'Free SOC labs (TryHackMe, Blue Team Labs)',
                                     'ISC2 Certified in Cybersecurity (free entry exam)'],
             'special_warning': 'Many government and bank security roles need a security clearance, and '
                                'checks of years spent abroad can take several months.',
             'max_score_without_cert': 85},

            # Security and infrastructure (added 2026-10-24, from "where the new jobs will be")
            {'id': 'security_engineer', 'sector': 'technology', 'title': 'Security Engineer / Security Architect',
             'tier': 2,
             'core_skills': ['Security architecture', 'Cloud security', 'Identity and access management (IAM)',
                             'Network security', 'Threat modeling'],
             'supporting_skills': ['Scripting (Bash or Python)', 'Vulnerability management',
                                   'Infrastructure as code (Terraform)', 'Incident response', 'AI security'],
             'missing_certifications': ['CISSP, CCSP or a cloud security certification (preferred)'],
             'terminology_gap': '"Security Engineer" and "Security Architect" are used in Canada too; some '
                                'employers post the same work as "Cloud Security Specialist" or "Information '
                                'Security Architect". ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['A cloud security certification (e.g. AWS Security Specialty or Azure '
                                     'Security Engineer AZ-500)',
                                     'Write up one security design you led: the threats, the controls and the '
                                     'trade-offs',
                                     'For AI security roles, learn the OWASP Top 10 for LLM applications'],
             'special_warning': 'Many government and bank security roles need a security clearance, and '
                                'checks of years spent abroad can take several months.',
             'max_score_without_cert': 85},

            {'id': 'network_infrastructure', 'sector': 'technology',
             'title': 'Network / Infrastructure Specialist', 'tier': 1,
             'core_skills': ['Networking (routing and switching)', 'Windows Server or Active Directory', 'Linux',
                             'Network security', 'Virtualization (VMware or Hyper-V)'],
             'supporting_skills': ['Cloud platform (AWS/Azure/GCP)', 'Scripting (Bash or Python)',
                                   'Backup and disaster recovery', 'Monitoring and logging'],
             'missing_certifications': ['CCNA or CompTIA Network+ (preferred)'],
             'terminology_gap': '"Network Engineer" and "Infrastructure Engineer" abroad are often posted as '
                                '"Network Administrator", "Network Analyst", "Systems Administrator" or '
                                '"Infrastructure Specialist" in Canada. ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['CompTIA Network+ or Cisco CCNA',
                                     'Home lab with Cisco Packet Tracer (free) and a Windows Server trial',
                                     'Azure Administrator (AZ-104) for employers that run Microsoft 365'],
             'max_score_without_cert': 85},

            # AI roles (added 2026-10-21). Data Scientist / Machine Learning Developer is above.
            {'id': 'ai_llm_developer', 'sector': 'ai', 'title': 'AI / LLM Application Developer', 'tier': 3,
             'core_skills': ['Python', 'Large language models (LLMs)', 'Retrieval-augmented generation (RAG)',
                             'Prompt engineering', 'REST APIs'],
             'supporting_skills': ['Vector databases', 'LangChain or LlamaIndex', 'Cloud platform (AWS/Azure/GCP)'],
             'missing_certifications': [],
             'terminology_gap': '"AI Engineer", "GenAI Engineer" and "LLM Engineer" abroad are often posted as '
                                '"AI Developer" or "Generative AI Developer" in Canada. ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['Build and deploy one RAG app on public data, with a write-up of how you '
                                     'tested it', 'Learn evaluation of LLM output (accuracy, safety)',
                                     'Cloud AI certification (e.g. Azure AI Engineer Associate)'],
             'max_score_without_cert': 100},

            {'id': 'mlops_specialist', 'sector': 'ai',
             'title': 'MLOps / Machine Learning Platform Specialist', 'tier': 3,
             'core_skills': ['Python', 'Model deployment', 'Docker/Kubernetes', 'CI/CD pipelines', 'Model monitoring'],
             'supporting_skills': ['MLflow or Kubeflow', 'Cloud platform (AWS/Azure/GCP)', 'Linux'],
             'missing_certifications': ['Cloud ML certification (preferred)'],
             'terminology_gap': '"MLOps Engineer" or "ML Platform Engineer" abroad. ' + ENGINEER_TITLE_NOTE,
             'recommended_actions': ['Deploy a model with monitoring and a CI/CD pipeline, end to end',
                                     'AWS Machine Learning or Azure AI Engineer certification', 'MLflow tutorials'],
             'max_score_without_cert': 85},

            {'id': 'ai_product_manager', 'sector': 'ai', 'title': 'AI Product Manager', 'tier': 2,
             'core_skills': ['Product roadmap', 'AI/ML fundamentals', 'User research', 'Agile/Scrum', 'Product metrics'],
             'supporting_skills': ['Stakeholder alignment', 'Responsible AI', 'Jira'],
             'missing_certifications': [],
             'recommended_actions': ['Ship or spec one AI feature with success metrics',
                                     'Short AI course for product managers', 'Learn AI risk basics (NIST AI RMF)'],
             'max_score_without_cert': 100},

            {'id': 'ai_governance_analyst', 'sector': 'finance',
             'title': 'AI Governance / Responsible AI Analyst', 'tier': 2,
             'core_skills': ['AI risk assessment', 'Model risk management', 'Regulatory compliance',
                             'Policy development', 'Audit support'],
             'supporting_skills': ['OSFI guidelines (E-23, Basel III)', 'Responsible AI', 'Report writing'],
             'missing_certifications': ['IAPP AIGP (preferred)'],
             'terminology_gap': 'Any employer that uses AI hires for this: banks and insurers, tech companies, '
                                'health care and government. It often sits inside risk, compliance, privacy or model '
                                'risk teams. Canadian banks follow OSFI Guideline E-23, which covers AI models; '
                                'postings also cite the NIST AI RMF, ISO/IEC 42001 and the EU AI Act (its high-risk '
                                'rules apply from December 2027). Bill C-36, a federal privacy bill that would add '
                                'rules on automated decisions, is before Parliament and not law yet.',
             'recommended_actions': ['IAPP AIGP',
                                     'Read OSFI Guideline E-23 and the NIST AI RMF (both free), and learn what '
                                     'ISO/IEC 42001 asks for',
                                     'Pick a system from the federal AI register (open.canada.ca) and write an '
                                     'impact assessment of it with the free Algorithmic Impact Assessment questions'],
             'max_score_without_cert': 85},

            # Banking
            {'id': 'personal_banking_advisor', 'sector': 'finance',
             'title': 'Personal Banking Advisor / Financial Services Representative', 'tier': 3,
             'core_skills': ['Client needs assessment', 'Banking products', 'Upselling', 'Client communication',
                             'KYC/KYB'],
             'supporting_skills': ['CRM software', 'Cash handling', 'Issue resolution'],
             'missing_certifications': ['Mutual fund licence (preferred; banks often sponsor it after hire)'],
             'terminology_gap': 'A Nigerian bank "Relationship Officer" or "Customer Service Officer" is closest '
                                'to "Personal Banking Associate / Advisor" or "Financial Services Representative" '
                                'at a Canadian branch.',
             'recommended_actions': ['Investment Funds in Canada (IFC) or Canadian Securities Course (CSC)',
                                     'Learn RRSP, TFSA and FHSA basics', 'Show sales and referral numbers from past roles'],
             'max_score_without_cert': 85},

            {'id': 'financial_advisor', 'sector': 'finance', 'title': 'Financial Advisor / Planner', 'tier': 2,
             'core_skills': ['Financial planning', 'Investment products', 'Client needs assessment',
                             'Retirement planning (RRSP/TFSA)', 'Regulatory compliance'],
             'supporting_skills': ['CRM software', 'Relationship building', 'Presentation skills'],
             'missing_certifications': ['Securities or mutual fund licence (CSC or IFC)', 'CFP (preferred)'],
             'terminology_gap': 'Selling investments in Canada needs registration with the provincial securities '
                                'regulator, usually after the CSC or IFC course.',
             'recommended_actions': ['Canadian Securities Course (CSC) or IFC', 'Learn RRSP, TFSA, RESP and FHSA rules',
                                     'Start as a Personal Banking Advisor while you get licensed'],
             'max_score_without_cert': 70},

            {'id': 'credit_analyst', 'sector': 'finance', 'title': 'Credit Analyst / Credit Adjudicator', 'tier': 2,
             'core_skills': ['Credit analysis', 'Financial statement analysis', 'Risk assessment', 'Loan underwriting',
                             'Excel (advanced)'],
             'supporting_skills': ['Report writing', 'Market research', 'Stakeholder communication'],
             'missing_certifications': [],
             'terminology_gap': 'A Nigerian bank "Credit Officer" or "Credit Analyst" maps to "Credit Analyst" or '
                                '"Credit Adjudicator" (retail or commercial) in Canada.',
             'recommended_actions': ['Credit analysis course (e.g. CSI or Moody\'s)', 'Excel financial modeling',
                                     'Write up a credit memo on a public company'],
             'max_score_without_cert': 100},

            {'id': 'fraud_analyst', 'sector': 'finance', 'title': 'Fraud Analyst / Investigator', 'tier': 3,
             'core_skills': ['Fraud detection', 'Transaction monitoring', 'Case management', 'Investigation',
                             'Data analysis'],
             'supporting_skills': ['Excel', 'Report writing', 'Client communication'],
             'missing_certifications': ['CFE (preferred)'],
             'recommended_actions': ['ACFE Certified Fraud Examiner (CFE)', 'Learn common Canadian fraud types '
                                     '(Canadian Anti-Fraud Centre, free)', 'Excel and SQL for case analysis'],
             'max_score_without_cert': 85},

            {'id': 'operational_risk_analyst', 'sector': 'finance', 'title': 'Operational Risk Analyst', 'tier': 2,
             'core_skills': ['Operational risk management', 'Risk and control self-assessment (RCSA)',
                             'Control testing', 'Regulatory compliance', 'Issue management'],
             'supporting_skills': ['Risk assessment', 'Report writing', 'Excel'],
             'missing_certifications': ['FRM or PRM (preferred)'],
             'terminology_gap': 'A Nigerian bank "Risk Officer" or "Internal Control Officer" doing controls work '
                                'is closest to "Operational Risk Analyst" or "Risk and Control Analyst" in Canada.',
             'recommended_actions': ['FRM Part I or PRM', 'Read OSFI Guideline E-21 (operational risk, free)',
                                     'Show RCSA or control-testing results from past roles'],
             'max_score_without_cert': 85},

            {'id': 'internal_auditor', 'sector': 'finance', 'title': 'Internal Auditor', 'tier': 2,
             'core_skills': ['Internal audit', 'Audit planning', 'Control testing', 'Risk assessment', 'Audit reporting'],
             'supporting_skills': ['Excel', 'Data analysis', 'IFRS standards'],
             'missing_certifications': ['CIA or CPA (preferred)'],
             'recommended_actions': ['IIA Certified Internal Auditor (CIA)', 'CPA (ICAN members get exemptions)',
                                     'Data analytics for audit (Excel, ACL or IDEA)'],
             'max_score_without_cert': 85},

            # Government and public sector (federal, provincial and municipal)
            {'id': 'policy_analyst', 'sector': 'public_sector', 'title': 'Policy Analyst', 'tier': 3,
             'core_skills': ['Policy research', 'Policy development', 'Briefing notes', 'Stakeholder consultation',
                             'Report writing'],
             'supporting_skills': ['Data analysis', 'Legislative interpretation', 'Project management'],
             'missing_certifications': [],
             'terminology_gap': 'Federal policy jobs are mostly in the EC group; provinces use titles like "Policy '
                                'and Program Analyst"; cities post "Policy Advisor" or "Policy Coordinator".',
             'recommended_actions': ['Write two sample briefing notes in Canadian format', 'Learn plain-language '
                                     'writing', 'Apply to recruitment programs (e.g. federal RPL or provincial '
                                     'internships)'],
             'special_warning': PUBLIC_SECTOR_NOTE,
             'max_score_without_cert': 100},

            {'id': 'program_officer', 'sector': 'public_sector', 'title': 'Program Officer / Program Coordinator',
             'tier': 3,
             'core_skills': ['Program delivery', 'Program evaluation', 'Eligibility assessment',
                             'Stakeholder communication', 'Documentation'],
             'supporting_skills': ['Budget tracking', 'Report writing', 'Microsoft Office'],
             'missing_certifications': [],
             'terminology_gap': 'NGO "Programme Officer" or "Grants Officer" work maps to "Program Officer" (federal PM '
                                'group) or "Program Coordinator" (provinces and cities). Dedicated monitoring and '
                                'evaluation work maps to Monitoring and Evaluation Officer.',
             'recommended_actions': ['Describe past programs with numbers (budget, people served, results)',
                                     'Learn results-based management and logic models',
                                     'Watch federal, provincial and city job sites weekly'],
             'special_warning': PUBLIC_SECTOR_NOTE,
             'max_score_without_cert': 100},

            # No certification gate: M&E has no licence in Canada and the CES Credentialed
            # Evaluator designation is voluntary (Banks, 2026-10-23).
            {'id': 'monitoring_and_evaluation_officer', 'sector': 'public_sector',
             'title': 'Monitoring and Evaluation Officer / MEL Officer',
             'tier': 3,
             'core_skills': ['Monitoring and evaluation', 'Program evaluation', 'Indicator design',
                             'Data collection', 'Data analysis', 'Report writing'],
             'supporting_skills': ['Results-based management', 'Logic models', 'Survey design',
                                   'Microsoft Excel', 'Power BI', 'Funder reporting'],
             'missing_certifications': [],
             'terminology_gap': 'NGO titles "M&E Officer", "MEL Officer" and "Monitoring, Evaluation and '
                                'Learning Advisor" map to this role in Canada; government postings also use '
                                '"Evaluation Officer" and "Performance Measurement Analyst".',
             'recommended_actions': ['Describe past programs with numbers (people reached, outcomes measured, '
                                     'reports delivered)',
                                     'Learn results-based management, logic models and theory of change',
                                     'Get comfortable with data collection tools such as Kobo Toolbox and '
                                     'dashboards in Excel or Power BI',
                                     'The Canadian Evaluation Society Credentialed Evaluator designation is an '
                                     'asset, not a requirement'],
             'special_warning': PUBLIC_SECTOR_NOTE,
             'max_score_without_cert': 100},

            {'id': 'client_services_officer', 'sector': 'public_sector',
             'title': 'Client Services Officer (Service Canada, CRA, 311)', 'tier': 3,
             'core_skills': ['Client communication', 'Eligibility assessment', 'Issue resolution',
                             'Data entry accuracy', 'Confidentiality'],
             'supporting_skills': ['Microsoft Office', 'Multitasking', 'French language'],
             'missing_certifications': [],
             'terminology_gap': 'Service Canada hires "Citizen Services Officers" and "Payment Services Officers" '
                                '(PM-01), the CRA hires "Call Centre Agents", and cities hire "311 Customer Service '
                                'Representatives". A good entry point to public service.',
             'recommended_actions': ['Practise situational and written tests used in federal hiring',
                                     'Show volume and accuracy from past customer service roles',
                                     'Free French courses if you are aiming at bilingual roles'],
             'special_warning': PUBLIC_SECTOR_NOTE,
             'max_score_without_cert': 100},

            {'id': 'procurement_officer', 'sector': 'public_sector', 'title': 'Procurement / Contracting Officer',
             'tier': 3,
             'core_skills': ['Procurement planning', 'RFP preparation and evaluation', 'Contract management',
                             'Vendor management', 'Procurement policy and trade agreements'],
             'supporting_skills': ['Negotiation', 'Excel', 'Report writing'],
             'missing_certifications': ['SCMP (preferred)'],
             'terminology_gap': 'Federal buyers are in the PG group ("Procurement Officer", "Contracting '
                                'Officer"); provinces, cities, universities and banks post "Buyer" or "Procurement '
                                'Specialist".',
             'recommended_actions': ['Supply Chain Canada SCMP', 'Learn the Canadian Free Trade Agreement basics',
                                     'Browse public tenders on CanadaBuys to learn the language'],
             'max_score_without_cert': 85},

            {'id': 'communications_advisor', 'sector': 'marketing', 'title': 'Communications Advisor', 'tier': 3,
             'core_skills': ['Communications planning', 'Writing and editing', 'Media relations', 'Social media',
                             'Stakeholder communication'],
             'supporting_skills': ['Plain language writing', 'Issues management', 'Content creation'],
             'missing_certifications': [],
             'terminology_gap': '"Corporate Communications Officer" or "PR Officer" abroad = "Communications '
                                'Advisor" or "Communications Officer" at Canadian banks, governments and cities. '
                                'The Government of Canada posts these in its IS (Information Services) group.',
             'recommended_actions': ['Portfolio of 3-5 writing samples (news release, web page, social posts)',
                                     'Learn Canadian Press style', 'Plain-language writing course'],
             'max_score_without_cert': 100},
            # AI & Machine Learning (Banks, 2026-10-21): AI safety roles plus the wider AI career map
            {'id': 'ai_safety_researcher', 'sector': 'ai', 'title': 'AI Safety / Alignment Researcher', 'tier': 2,
             'core_skills': ['Python', 'Machine learning', 'Deep learning (PyTorch)', 'Research methods',
                             'Technical writing'],
             'supporting_skills': ['Interpretability', 'Reinforcement learning', 'Linear algebra and probability'],
             'missing_certifications': [],
             'terminology_gap': 'Postings say "Research Scientist", "Research Engineer" or "Member of Technical '
                                'Staff" on a safety, alignment or interpretability team. ' + AI_SAFETY_NOTE,
             'recommended_actions': ['Free AI safety course (BlueDot Impact)',
                                     'Work through the free ARENA alignment curriculum',
                                     'Replicate one published safety paper and write it up publicly',
                                     'Apply to research programs such as MATS'],
             'max_score_without_cert': 100,
             'special_warning': 'Few roles and strong competition. A public research project or paper usually '
                                'counts for more than a job title. Expect a structured path of 6-18 months.'},

            {'id': 'ai_evals_red_team', 'sector': 'ai', 'title': 'AI Evaluations & Red-Teaming Specialist',
             'tier': 3,
             'core_skills': ['Testing methodology', 'Python', 'Large language models (LLMs)', 'Prompt engineering',
                             'Report writing'],
             'supporting_skills': ['Security testing', 'Data analysis', 'Risk assessment'],
             'missing_certifications': [],
             'terminology_gap': 'QA testers, security analysts and auditors move into this. Postings say "AI '
                                'Evaluations Engineer", "Red Teamer", "Model Behaviour Analyst" or "AI Quality '
                                'Analyst". ' + AI_SAFETY_NOTE,
             'recommended_actions': ['Learn Inspect, the open-source evaluation framework from the UK AI '
                                     'Security Institute', 'Build and publish one evaluation of an open model',
                                     'Free AI safety course (BlueDot Impact)'],
             'max_score_without_cert': 100},

            {'id': 'ai_policy_analyst', 'sector': 'ai', 'title': 'AI Policy Analyst (AI Safety & Governance)',
             'tier': 3,
             'core_skills': ['Policy research', 'AI risk assessment', 'Briefing notes', 'Stakeholder consultation',
                             'Report writing'],
             'supporting_skills': ['AI/ML fundamentals', 'Regulatory compliance', 'Legislative interpretation'],
             'missing_certifications': [],
             'terminology_gap': 'Lawyers, compliance officers, economists and public servants move into this. '
                                'Postings say "AI Policy Analyst", "Technology Policy Advisor" or "Digital Policy '
                                'Analyst". ' + PUBLIC_SECTOR_NOTE,
             'recommended_actions': ['Free AI governance course (BlueDot Impact)',
                                     'Read the NIST AI RMF, the EU AI Act summary and Canada\'s voluntary code of '
                                     'conduct on generative AI', 'Write one 2-page policy brief on an AI risk'],
             'max_score_without_cert': 100},

            {'id': 'trust_safety_specialist', 'sector': 'ai', 'title': 'Trust & Safety Specialist', 'tier': 3,
             'core_skills': ['Policy enforcement', 'Investigation', 'Risk assessment', 'Case management',
                             'Content moderation'],
             'supporting_skills': ['Fraud detection', 'Data analysis', 'Report writing'],
             'missing_certifications': [],
             'terminology_gap': 'Fraud, AML and compliance investigators fit well. Postings say "Trust & Safety '
                                'Analyst", "Integrity Specialist", "Platform Policy Analyst" or "AI Safety '
                                'Operations".',
             'recommended_actions': ['Free Trust & Safety curriculum (Trust & Safety Professional Association)',
                                     'Rewrite your fraud or AML cases as policy-enforcement examples',
                                     'Learn how AI products handle misuse (read a few public usage policies)'],
             'max_score_without_cert': 100},

            {'id': 'ai_trainer', 'sector': 'ai', 'title': 'AI Trainer / AI Data Specialist', 'tier': 1,
             'core_skills': ['Domain expertise in target industry', 'Writing and editing', 'Attention to detail',
                             'Data labelling', 'Quality assurance'],
             'supporting_skills': ['Prompt engineering', 'Research skills', 'Excel'],
             'missing_certifications': [],
             'terminology_gap': 'Accountants, lawyers, nurses, engineers and teachers are hired as subject-matter '
                                'experts to write and check AI answers in their field. Postings say "AI Trainer", '
                                '"AI Data Specialist", "Annotation Specialist" or "Subject Matter Expert (AI)".',
             'recommended_actions': ['Apply directly through AI companies\' own careers pages',
                                     'Show 3 examples of you checking or correcting AI answers in your field',
                                     'Learn prompt engineering basics'],
             'max_score_without_cert': 100,
             'special_warning': 'Much of this work is contract or gig work with changing hours. Never pay to join '
                                'a platform or to get tasks: real platforms pay you.'},

            {'id': 'ai_adoption_lead', 'sector': 'ai', 'title': 'AI Adoption & Training Lead', 'tier': 3,
             'core_skills': ['Generative AI tools (e.g. Microsoft Copilot, ChatGPT)', 'Training delivery',
                             'Change management', 'Process improvement', 'Stakeholder communication'],
             'supporting_skills': ['Workflow automation (Power Automate or Zapier)', 'Project management',
                                   'Responsible AI'],
             'missing_certifications': ['Microsoft Azure AI Fundamentals (AI-900) (preferred)'],
             'terminology_gap': 'Trainers, HR, business analysts and project managers move into this. Postings '
                                'say "AI Adoption Lead", "AI Enablement Specialist", "Copilot Champion" or '
                                '"Digital Transformation Specialist (AI)".',
             'recommended_actions': ['Microsoft Azure AI Fundamentals (AI-900)',
                                     'Automate one real workflow with AI and write up the time saved',
                                     'Run a short AI literacy session and collect feedback'],
             'max_score_without_cert': 100},

            {'id': 'ml_research_scientist', 'sector': 'ai', 'title': 'Machine Learning Research Scientist',
             'tier': 2,
             'core_skills': ['Deep learning (PyTorch)', 'Research methods', 'Research publications', 'Python',
                             'Linear algebra and probability'],
             'supporting_skills': ['Experiment design', 'Distributed training', 'Technical writing'],
             'missing_certifications': [],
             'terminology_gap': 'University lecturers and researchers with ML publications fit here. Industry also '
                                'posts "Applied Scientist" or "Research Engineer", which value strong engineering '
                                'over a PhD.',
             'recommended_actions': ['Put your papers and code on GitHub and Google Scholar',
                                     'Look at research programs at Mila, the Vector Institute and Amii',
                                     'Contribute to an open-source ML project'],
             'max_score_without_cert': 100},
        ]

        JOBS += LANE_JOBS + QUALIFY_JOBS + RISK_PRIVACY_JOBS + COMMS_JOBS + AUDIT_NEW_JOBS + MEMBER_PATH_JOBS
        # Retired roles (2026-10 audit); saved reports drop them at the next rescore_reports
        JOBS = [j for j in JOBS if j['id'] not in RETIRED_IDS]
        JobTitle.objects.filter(id__in=RETIRED_IDS).delete()

        created = 0
        for job_data in JOBS:
            apply_scan(job_data)
            job_data['summary'], job_data['day_to_day'] = ROLE_INFO.get(job_data['id'], ('', []))
            _, was_created = JobTitle.objects.update_or_create(
                id=job_data['id'],
                defaults=job_data,
            )
            if was_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done. {created} new job titles created, {len(JOBS) - created} updated.'
        ))

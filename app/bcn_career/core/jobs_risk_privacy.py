"""Risk and privacy roles (Banks, 2026-10-22): popular fields where Nigerian bank, audit and law
backgrounds transfer well. Operational Risk, Model Validation, Internal Auditor and Compliance stay
under Finance, where bank staff look first.

Hiring here is person by person: lawyers move into privacy without exams, and risk staff are hired on
experience. So no certificate caps a score (max_score_without_cert 100, nothing in
missing_certifications); certificates appear as optional next steps only.

seed_jobs adds these to its JOBS list. Their summaries live in role_summaries.ROLE_INFO.
"""

RISK_PRIVACY_JOBS = [
    # ── Risk ──
    {'id': 'enterprise_risk_analyst', 'sector': 'risk_privacy', 'title': 'Risk Manager / Enterprise Risk Analyst',
     'tier': 2,
     'core_skills': ['Enterprise risk management', 'Risk assessment', 'Risk register', 'Risk reporting',
                     'Stakeholder communication'],
     'supporting_skills': ['Regulatory compliance', 'Control testing', 'Excel'],
     'missing_certifications': [],
     'terminology_gap': '"Head, Risk Management" or "Risk Management Officer" in Nigeria is usually posted as '
                        '"Enterprise Risk Analyst", "Risk Manager" or "ERM Specialist" in Canada.',
     'recommended_actions': ['Show the risk registers, risk appetite work and board reports you have led',
                             'Optional: PRM, FRM or the RIMS-CRMP if employers in your target field ask for it',
                             'Read OSFI Guideline E-21 (operational risk and resilience, free)'],
     'max_score_without_cert': 100},

    {'id': 'it_risk_grc_analyst', 'sector': 'risk_privacy', 'title': 'IT Risk / GRC Analyst', 'tier': 2,
     'core_skills': ['IT control frameworks', 'IT audit', 'Risk assessment', 'Control testing',
                     'Regulatory compliance'],
     'supporting_skills': ['Third-party risk', 'Policy development', 'Documentation'],
     'missing_certifications': [],
     'terminology_gap': 'GRC means governance, risk and compliance. IT auditors, information security officers '
                        'and internal control staff move into these roles.',
     'recommended_actions': ['Map controls you have tested to ISO 27001 or the NIST Cybersecurity Framework',
                             'Optional: ISACA CISA or CRISC',
                             'Learn one GRC tool, such as ServiceNow GRC or Archer'],
     'max_score_without_cert': 100},

    {'id': 'third_party_risk_analyst', 'sector': 'risk_privacy', 'title': 'Third-Party / Vendor Risk Analyst',
     'tier': 2,
     'core_skills': ['Third-party risk', 'Risk assessment', 'Due diligence', 'Contract review',
                     'Risk reporting'],
     'supporting_skills': ['Vendor management', 'Regulatory compliance', 'Excel', 'AI vendor risk'],
     'missing_certifications': [],
     'terminology_gap': 'Procurement, KYC and compliance staff who checked suppliers or partners move into this. '
                        'Canadian banks follow OSFI Guideline B-10 (third-party risk).',
     'recommended_actions': ['Read OSFI Guideline B-10 (third-party risk management, free)',
                             'Show supplier reviews or due diligence you have done, including AI tools: how they '
                             'use your data, how they were tested and what the contract says',
                             'Optional: Shared Assessments CTPRP'],
     'max_score_without_cert': 100},

    {'id': 'business_continuity_analyst', 'sector': 'risk_privacy',
     'title': 'Business Continuity / Resilience Analyst', 'tier': 2,
     'core_skills': ['Business continuity planning', 'Business impact analysis', 'Risk assessment',
                     'Incident response', 'Documentation'],
     'supporting_skills': ['Stakeholder communication', 'Training delivery', 'Project management'],
     'missing_certifications': [],
     'terminology_gap': 'Disaster recovery, BCP and operations staff move into this. Canadian postings also say '
                        '"Operational Resilience Analyst".',
     'recommended_actions': ['Show continuity plans or tests you have run',
                             'Optional: DRI International ABCP or CBCP',
                             'Read OSFI Guideline E-21 on operational resilience (free)'],
     'max_score_without_cert': 100},

    {'id': 'insurance_underwriter', 'sector': 'risk_privacy', 'title': 'Insurance Underwriter', 'tier': 2,
     'core_skills': ['Insurance underwriting', 'Risk assessment', 'Policy wording', 'Pricing and rating',
                     'Broker communication'],
     'supporting_skills': ['Data analysis', 'Excel', 'Documentation'],
     'missing_certifications': [],
     'terminology_gap': 'An "Underwriter" or "Underwriting Officer" at a Nigerian insurer is the same job in '
                        'Canada. The Canadian designation is the CIP, which many people complete while working.',
     'recommended_actions': ['Name the lines you underwrote (property, motor, marine, life) on your resume',
                             'Optional: start the Chartered Insurance Professional (CIP) courses',
                             'Look at Underwriting Assistant roles if you are new to Canadian insurers'],
     'max_score_without_cert': 100},

    # ── Privacy ──
    {'id': 'privacy_analyst', 'sector': 'risk_privacy', 'title': 'Privacy Analyst / Privacy Officer', 'tier': 2,
     'core_skills': ['Privacy and data protection law', 'Privacy impact assessment', 'Data mapping',
                     'Privacy breach response', 'Policy development'],
     'supporting_skills': ['Access and correction requests', 'Training delivery', 'Contract review'],
     'missing_certifications': [],
     'terminology_gap': 'A "Data Protection Officer" (DPO) in Nigeria is usually a "Privacy Officer" or '
                        '"Privacy Analyst" in Canada. Work under the NDPA, NDPR or GDPR carries over to '
                        'Canada\'s PIPEDA and Alberta\'s privacy laws. Lawyers often move into privacy without '
                        'a Canadian licence or exam. Bill C-36, a federal privacy bill before Parliament (not law '
                        'yet), would add rules on automated decisions, so AI now comes up in privacy work.',
     'recommended_actions': ['Show the privacy impact assessments, data maps or breach responses you have done',
                             'Learn PIPEDA and the privacy law in your province (Alberta has its own)',
                             'Optional: IAPP CIPP/C, the Canadian privacy certificate'],
     'max_score_without_cert': 100},

    {'id': 'privacy_program_manager', 'sector': 'risk_privacy', 'title': 'Privacy Program Manager', 'tier': 3,
     'core_skills': ['Privacy program management', 'Privacy and data protection law', 'Privacy impact assessment',
                     'Policy development', 'Stakeholder communication'],
     'supporting_skills': ['Privacy breach response', 'Training delivery', 'Risk reporting'],
     'missing_certifications': [],
     'terminology_gap': 'Senior Data Protection Officers and legal or compliance leads move into this. Postings '
                        'also say "Privacy Lead" or "Manager, Privacy".',
     'recommended_actions': ['Show a privacy program you built or ran: policies, training, assessments',
                             'Optional: IAPP CIPM (program management) or CIPP/C',
                             'Join your local IAPP KnowledgeNet chapter for events'],
     'max_score_without_cert': 100},

    {'id': 'data_governance_analyst', 'sector': 'risk_privacy', 'title': 'Data Governance Analyst', 'tier': 2,
     'core_skills': ['Data governance', 'Data quality', 'Data mapping', 'Policy development', 'Documentation'],
     'supporting_skills': ['SQL', 'Privacy and data protection law', 'Stakeholder communication'],
     'missing_certifications': [],
     'terminology_gap': 'Data analysts, MIS officers and privacy staff move into this. It sits between privacy '
                        'and data teams.',
     'recommended_actions': ['Show data dictionaries, data quality checks or data maps you have built',
                             'Learn the basics of a data catalogue tool, such as Collibra or Microsoft Purview',
                             'Optional: DAMA CDMP'],
     'max_score_without_cert': 100},

    # Career knowledge base (Banks, 2026-12-12): from the risk analyst to AVP, market and liquidity risk story.
    {'id': 'market_liquidity_risk_analyst', 'sector': 'risk_privacy', 'title': 'Market / Liquidity Risk Analyst',
     'tier': 3,
     'core_skills': ['Market risk', 'Liquidity risk', 'Risk reporting', 'Excel (advanced)',
                     'Presenting to senior management'],
     'supporting_skills': ['Treasury products', 'Credit risk', 'Operational risk', 'Python or SQL'],
     'missing_certifications': [],
     'terminology_gap': '"Market Risk Officer" or "Treasury Risk Officer" at a bank abroad = "Market Risk Analyst" '
                        'or "Liquidity Risk Analyst" in Canada.',
     'recommended_actions': ['Optional: the CFA or FRM, which Canadian banks recognise',
                             'Apply to international banks operating in Canada as well as the large Canadian banks',
                             'Read OSFI\'s Liquidity Adequacy Requirements guideline (free)'],
     'max_score_without_cert': 100},
]

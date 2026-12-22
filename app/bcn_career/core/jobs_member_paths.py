"""Roles members moved into that the app didn't have (Banks, 2026-12-12).

Found by the career knowledge base (core/career_paths.py, `missing_from_app`): BCN members told us in
career-story interviews that they now work as these, so members with the same background should see them.
Skills and advice come from those interviews plus the usual wording of Canadian postings. No market-scan
entry yet (the October 2026 scan covered the roles seeded then).

The fourth, Market / Liquidity Risk Analyst, lives with the other risk roles in core/jobs_risk_privacy.py.

Revenue Operations / GTM Analyst (Banks, 2026-12-22): data analysts in the community are moving into revenue
and go-to-market work (dashboards and funnels for sales, marketing and product, CAC and conversion), so data
analysts should see it as a path. Not from an interview yet, so no career_paths entry.
seed_jobs adds MEMBER_PATH_JOBS to its JOBS list. Summaries live in role_summaries.ROLE_INFO.
"""

MEMBER_PATH_JOBS = [
    # From the soil technician to pricing analyst story
    {'id': 'pricing_analyst', 'sector': 'finance', 'title': 'Pricing Analyst', 'tier': 3,
     'core_skills': ['Excel (advanced)', 'Power BI or Tableau', 'Pricing analysis', 'Margin analysis', 'SQL'],
     'supporting_skills': ['Python', 'Competitor price tracking', 'Vendor cost and rebate analysis',
                           'Data storytelling'],
     'missing_certifications': [],
     'terminology_gap': 'Pricing work is posted as "Pricing Analyst", "Pricing and Promotions Analyst" or '
                        '"Commercial Analyst" in Canada, in retail, distribution, insurance and manufacturing.',
     'recommended_actions': ['Build a project on a Canadian company\'s public numbers in the industry you want',
                             'Learn the pricing terms of that industry (margins, key value items, promotions)',
                             'Put your best project at the top of your resume if your job titles don\'t match'],
     'max_score_without_cert': 100},

    # From the project manager to technical program manager story
    {'id': 'technical_program_manager', 'sector': 'technology', 'title': 'Technical Program Manager', 'tier': 2,
     'core_skills': ['Program management', 'Technical delivery (cloud, networks or software)', 'Risk management',
                     'Stakeholder management', 'Roadmap planning'],
     'supporting_skills': ['Agile or SAFe', 'Executive reporting', 'Business case', 'Vendor management'],
     'missing_certifications': ['PMP (preferred)'],
     'terminology_gap': '"Delivery Manager" or "IT Project Manager" abroad can fit "Technical Program Manager" '
                        'in Canada when you led several technical projects toward one goal.',
     'recommended_actions': ['PMP (the base expectation for project and program managers)',
                             'Show projects you grouped into a program, and the outcome leaders got from it',
                             'Optional: a SAFe Release Train Engineer certificate'],
     'max_score_without_cert': 85},

    # From the food scientist to product development manager story
    {'id': 'food_product_developer', 'sector': 'science_agriculture',
     'title': 'Food Product Developer / Product Development Scientist', 'tier': 2,
     'core_skills': ['Food product development', 'Formulation', 'Shelf life testing', 'Food labelling regulations',
                     'Plant trials and scale-up'],
     'supporting_skills': ['Product costing', 'Sensory evaluation', 'HACCP', 'Project management'],
     'missing_certifications': [],
     'terminology_gap': '"Food Scientist" or "R&D Officer" abroad is usually posted as "Product Developer" or '
                        '"Product Development Scientist" in Canada.',
     'recommended_actions': ['Rewrite your resume around results: cost, shelf life, compliance and speed to market',
                             'Learn Canadian Food Inspection Agency (CFIA) labelling rules',
                             'Apply to flavour houses, ingredient suppliers and co-manufacturers, not only big brands'],
     'max_score_without_cert': 100},

    # Data analysts moving closer to revenue (Banks, 2026-12-22)
    {'id': 'revenue_operations_analyst', 'sector': 'technology', 'title': 'Revenue Operations / GTM Analyst',
     'tier': 3,
     'core_skills': ['SQL (advanced)', 'Power BI or Tableau', 'CRM (Salesforce or HubSpot)',
                     'Funnel and conversion analysis', 'Sales forecasting'],
     'supporting_skills': ['Excel', 'Customer acquisition cost (CAC)', 'Launch planning', 'Data storytelling',
                           'Python'],
     'missing_certifications': [],
     'terminology_gap': 'This work is posted as "Revenue Operations Analyst", "Sales Operations Analyst", '
                        '"Marketing Operations Analyst" or "GTM Analyst" in Canada, often at software companies.',
     'recommended_actions': ['Free Salesforce Trailhead or HubSpot Academy courses',
                             'Build a funnel dashboard on sample sales data: leads to customers, conversion at '
                             'each step and the cost to win a customer',
                             'On your resume, show the reports you built for sales or marketing teams and '
                             'what they changed'],
     'max_score_without_cert': 100},
]

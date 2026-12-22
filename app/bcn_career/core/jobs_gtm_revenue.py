"""GTM / Revenue Operations analyst lane (Banks, 2026-12-22).

Data analysts are moving closer to revenue: building the dashboards and funnels that show how
customers are won, what they cost to acquire (CAC) and where they drop out, and sitting with
product, sales and marketing on launch plans. The app only had Data Analyst and Product Marketing
Manager, so a member with funnel, CAC and CRM reporting experience matched neither well.

seed_jobs adds GTM_REVENUE_JOBS to its JOBS list. The summary lives in role_summaries.ROLE_INFO.
No market-scan entry yet (the October 2026 scan covered the roles seeded then).
"""

GTM_REVENUE_JOBS = [
    {'id': 'gtm_revenue_analyst', 'sector': 'technology',
     'title': 'GTM Analyst / Revenue Operations Analyst', 'tier': 3,
     'core_skills': ['SQL', 'Revenue funnel analysis (CAC and conversion)',
                     'CRM reporting (Salesforce or HubSpot)', 'Dashboards (Power BI or Tableau)',
                     'Go-to-market launch planning'],
     'supporting_skills': ['Excel or Google Sheets', 'Google Analytics', 'A/B testing',
                           'Data storytelling', 'Stakeholder communication'],
     'missing_certifications': ['HubSpot Revenue Operations certification (preferred)',
                                'Salesforce Trailhead certification (preferred)'],
     'terminology_gap': 'Data analysts who move closer to revenue are posted as "GTM Analyst", '
                        '"Revenue Operations Analyst" or "RevOps Analyst" in Canada; "Sales Operations '
                        'Analyst", "Marketing Operations Analyst" and "Growth Analyst" are close '
                        'neighbours. The work sits across product, sales and marketing: funnel and '
                        'pipeline reporting, CAC and conversion by channel, and launch plans with '
                        'targets the teams are measured against.',
     'recommended_actions': ['Learn Salesforce or HubSpot reporting (Salesforce Trailhead and HubSpot '
                             'Academy are free)',
                             'Build one funnel dashboard project that shows CAC, conversion by stage '
                             'and channel, and pipeline, and write up what you would change',
                             'Learn how a product launch plan is built, then write a short '
                             'go-to-market case study from past work',
                             'Practise explaining revenue metrics to sales and marketing leaders, not '
                             'only to other analysts'],
     'max_score_without_cert': 85},
]

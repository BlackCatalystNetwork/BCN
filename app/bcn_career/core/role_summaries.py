"""What each role actually is, in plain words, for members who match a job they've never heard of.

One sentence (what the job does) plus up to three "typical day" points per role, keyed by JobTitle id.
seed_jobs copies these onto each JobTitle. Describe the work only: no salaries, no demand claims,
no figures (Banks, 2026-10-22).
"""

ROLE_INFO = {
    # Risk & privacy
    'market_liquidity_risk_analyst': (
        'Measures how changes in markets and cash flows could hurt a bank, and reports the risk to senior '
        'management.',
        ['Produce daily, weekly and monthly risk reports', 'Check risk levels against limits',
         'Present risk levels to senior management']),
    'enterprise_risk_analyst': (
        'Helps an organisation see its biggest risks across the whole business, and checks they are managed '
        'within the limits leaders have set.',
        ['Keep the risk register up to date with each team', 'Assess new and changing risks',
         'Report the risk picture to senior managers and the board']),
    'it_risk_grc_analyst': (
        'Checks that technology and information security risks are controlled and that the company meets the '
        'rules and standards that apply to it.',
        ['Test IT and security controls', 'Track risks, issues and fixes in a GRC tool',
         'Prepare evidence for auditors and regulators']),
    'third_party_risk_analyst': (
        'Checks the suppliers and partners a company relies on, so their problems don\'t become the company\'s '
        'problems.',
        ['Review new suppliers before contracts are signed', 'Send and assess risk questionnaires',
         'Monitor key suppliers and flag concerns']),
    'business_continuity_analyst': (
        'Plans how a business keeps running, or recovers quickly, when something goes wrong, such as an outage, '
        'fire or cyber attack.',
        ['Work out which services matter most and how fast they must recover', 'Write and update continuity plans',
         'Run tests and exercises, then fix the gaps']),
    'insurance_underwriter': (
        'Decides whether an insurer should cover a person or business, on what terms and at what price.',
        ['Review applications and risk information', 'Set terms and pricing within guidelines',
         'Work with brokers to answer questions and close deals']),
    'privacy_analyst': (
        'Helps an organisation collect, use and protect personal information lawfully, and handles privacy '
        'questions and incidents.',
        ['Review new projects for privacy risks (privacy impact assessments)',
         'Answer requests from people who want to see or correct their data', 'Help respond to privacy breaches']),
    'privacy_program_manager': (
        'Leads an organisation\'s privacy program: the policies, training and checks that keep personal '
        'information safe and lawful.',
        ['Set privacy policies and standards', 'Train staff and advise leaders on privacy',
         'Oversee assessments, breaches and reports to regulators']),
    'data_governance_analyst': (
        'Sets up the rules and records that keep an organisation\'s data accurate, well described and used '
        'properly.',
        ['Document where data lives and who owns it', 'Check and improve data quality',
         'Help teams follow data and privacy rules']),
    # Finance & banking
    'aml_analyst': (
        'Helps banks and payment companies spot and report money laundering and terrorist financing by '
        'reviewing customers and unusual transactions.',
        ['Review alerts on unusual transactions', 'Check customer identity and risk (KYC)',
         'Write up findings and file reports to FINTRAC, Canada\'s financial intelligence unit, when needed']),
    'financial_analyst': (
        'Prepares and explains the numbers behind a business: financial statements, budgets and forecasts, '
        'so managers can make decisions.',
        ['Prepare monthly reports and reconciliations', 'Explain why results differ from budget',
         'Build forecasts and models in Excel']),
    'business_analyst': (
        'Works out what a business needs from a process or system, writes it down clearly, and helps the '
        'project team deliver it.',
        ['Run workshops with staff to gather requirements', 'Map current and future processes',
         'Write user stories and test that the result works']),
    'compliance_officer': (
        'Makes sure a company follows the laws and regulations that apply to it, and fixes gaps before '
        'regulators find them.',
        ['Review policies against new rules', 'Monitor and test controls', 'Train staff and report issues to management']),
    'research_analyst': (
        'Researches companies, markets or economic trends and turns the findings into reports that guide '
        'investment or business decisions.',
        ['Gather and clean data from many sources', 'Analyse trends and build models', 'Write research notes and charts']),
    'quant_analyst': (
        'Uses maths, statistics and code to price financial products, measure risk or build trading and '
        'investment models.',
        ['Build and test pricing or risk models', 'Write code in Python or similar', 'Explain model results to traders or risk teams']),
    'quant_developer': (
        'Writes the fast, reliable software that runs a financial firm\'s pricing, risk and trading models.',
        ['Turn models into production code', 'Improve speed and reliability of trading systems', 'Work closely with quants and traders']),
    'model_validation_analyst': (
        'Independently checks a bank\'s financial and AI models to confirm they work as intended and meet '
        'regulatory rules.',
        ['Test model assumptions and data', 'Re-run and challenge model results', 'Write validation reports for risk committees']),
    'derivatives_structuring_analyst': (
        'Helps design and price financial products such as options, swaps and structured notes for clients '
        'and the bank\'s own trading.',
        ['Price and model derivative products', 'Prepare term sheets and client proposals', 'Work with sales, trading and legal teams']),
    'ai_governance_analyst': (
        'Makes sure an organisation, such as a bank, tech company, hospital or government, uses AI safely and '
        'legally, by assessing AI risks and setting the rules for how AI is built, bought and used.',
        ['Review new AI use cases for risk', 'Check models against rules such as OSFI E-23', 'Write policies and report to risk committees']),
    'personal_banking_advisor': (
        'Helps everyday customers at a bank branch with accounts, savings, credit and simple investments.',
        ['Meet customers in branch or by phone', 'Open accounts and recommend products', 'Follow up to build long-term relationships']),
    'financial_advisor': (
        'Helps individuals and families plan their money: saving, investing, retirement, insurance and tax.',
        ['Meet clients to understand their goals', 'Build and review financial plans', 'Recommend and explain investments']),
    'credit_analyst': (
        'Decides whether a person or business can be trusted with a loan, and on what terms.',
        ['Review financial statements and credit reports', 'Assess the risk of each application', 'Recommend approve, decline or conditions']),
    'fraud_analyst': (
        'Detects and investigates fraud, such as stolen cards, scams and fake accounts, to protect customers '
        'and the company.',
        ['Review suspicious activity alerts', 'Contact customers and investigate cases', 'Record findings and block fraud patterns']),
    'operational_risk_analyst': (
        'Finds and reduces the risks that come from a company\'s own processes, people, systems and suppliers.',
        ['Run risk and control assessments', 'Track incidents and losses', 'Report risks and fixes to management']),
    'internal_auditor': (
        'Independently checks that a company\'s controls, processes and records work as they should, and '
        'recommends improvements.',
        ['Plan and carry out audits', 'Test controls and review evidence', 'Write audit reports and follow up on fixes']),
    'client_services_officer': (
        'Looks after customers\' day-to-day requests at a bank or financial company, by phone, email or in person.',
        ['Answer client questions and process requests', 'Fix account problems', 'Pass complex cases to specialists']),

    # Insurance & accounting
    'accounts_payable': (
        'Makes sure a company pays its suppliers correctly and on time.',
        ['Check supplier invoices against orders and receipts', 'Code invoices and prepare payment runs',
         'Reconcile vendor statements and answer supplier questions']),
    'accounts_receivable': (
        'Makes sure a company bills its customers and collects what it is owed.',
        ['Send customer invoices', 'Apply incoming payments to accounts', 'Follow up on overdue balances']),
    'payroll_specialist': (
        'Makes sure employees are paid correctly and on time, with the right taxes and deductions.',
        ['Run payroll each pay period', 'Handle CPP, EI and tax deductions', 'Answer employee pay questions']),
    'underwriting_assistant': (
        'Supports insurance underwriters who decide what to insure and at what price.',
        ['Gather and check application details', 'Prepare files for underwriters', 'Update policies and answer broker questions']),
    'claims_adjuster': (
        'Investigates insurance claims, such as car accidents or home damage, and decides how much the '
        'insurer should pay.',
        ['Review claim details and evidence', 'Talk to customers, witnesses and repair shops', 'Agree a settlement and close the file']),

    # Technology
    'pricing_analyst': (
        'Works out the right price for products, so the business stays competitive for customers and protects '
        'its profit margins.',
        ['Pull sales data and competitor prices', 'Track how price changes affect sales',
         'Build reports and models for category managers']),
    'revenue_operations_analyst': (
        'Gives sales, marketing and product teams one view of the numbers, so leaders can see where revenue '
        'comes from and where customers drop off.',
        ['Build dashboards for the sales funnel and pipeline', 'Track conversion and the cost to win a customer '
         'by channel', 'Keep CRM data clean and help plan launches with sales, marketing and product']),
    'data_analyst': (
        'Turns raw data into answers: finds trends, builds reports and dashboards, and explains what the '
        'numbers mean.',
        ['Pull and clean data with SQL or Excel', 'Build dashboards in Power BI or Tableau', 'Present findings to managers']),
    'software_developer': (
        'Designs, writes and maintains the code behind apps, websites and business systems.',
        ['Write and review code', 'Fix bugs and add features', 'Work with a team in short sprints']),
    'it_support': (
        'Keeps staff computers, accounts and software working, and helps people when something goes wrong.',
        ['Answer help desk tickets', 'Set up laptops, accounts and access', 'Troubleshoot hardware and software problems']),
    'quality_analyst': (
        'Tests software before it reaches users, to catch bugs and make sure it works as intended.',
        ['Write and run test cases', 'Log and track bugs', 'Automate tests where possible']),
    'full_stack_developer': (
        'Builds both the parts of a website or web app users see and the systems behind it.',
        ['Build pages and features', 'Connect apps to databases and APIs', 'Fix bugs and deploy updates']),
    'mobile_developer': (
        'Builds and maintains apps for iPhone and Android phones.',
        ['Build app screens and features', 'Test on different devices', 'Release updates to the app stores']),
    'devops_cloud': (
        'Builds and runs the cloud systems and automation that let software teams release safely and often.',
        ['Manage cloud servers on AWS, Azure or GCP', 'Automate builds and deployments', 'Monitor systems and fix outages']),
    'data_engineer': (
        'Builds the pipelines that collect, clean and move data so analysts and data scientists can use it.',
        ['Build and schedule data pipelines', 'Design databases and data warehouses', 'Fix data quality problems']),
    'data_scientist': (
        'Uses statistics and machine learning to make predictions and find patterns that help a business decide.',
        ['Explore and prepare data', 'Build and test predictive models', 'Explain results to non-technical teams']),
    'cybersecurity_analyst': (
        'Protects a company\'s systems and data from hackers by watching for threats and responding to attacks.',
        ['Monitor security alerts', 'Investigate and respond to incidents', 'Check systems for weaknesses']),
    'security_engineer': (
        'Designs and builds the security of a company\'s cloud, networks and applications, including its AI '
        'systems, so attacks are stopped before they start.',
        ['Review designs for security risks', 'Set up access controls and cloud security tools',
         'Test systems and fix weaknesses']),
    'network_infrastructure': (
        'Builds and runs the networks, servers and systems that keep a company\'s staff and services connected.',
        ['Set up and fix network equipment', 'Manage servers and user accounts', 'Monitor systems and restore '
         'service after outages']),
    'business_systems_analyst': (
        'Connects business needs with technology, by working out how systems should change and making sure '
        'they do.',
        ['Gather requirements from users', 'Write specifications for developers', 'Test and support system changes']),

    # AI & machine learning
    'ai_llm_developer': (
        'Builds apps and AI agents on top of AI language models, such as chat assistants, search over company '
        'documents and automated workflows.',
        ['Connect apps to AI models through APIs', 'Build search over company documents (RAG)', 'Test AI answers for accuracy and safety']),
    'mlops_specialist': (
        'Puts machine learning models into real use and keeps them running reliably.',
        ['Deploy models to the cloud', 'Automate training and release pipelines', 'Monitor models for errors and drift']),
    'ai_product_manager': (
        'Decides what an AI product should do and leads the team that builds it, balancing user needs, '
        'business goals and AI risks.',
        ['Talk to users and set priorities', 'Write product plans and success measures', 'Work with engineers, designers and risk teams']),
    'ai_safety_researcher': (
        'Researches how to make advanced AI systems safe, honest and under human control.',
        ['Run experiments on AI models', 'Study how models work inside (interpretability)', 'Write up and share research findings']),
    'ai_evals_red_team': (
        'Tests AI systems to find where they fail or could be misused, before the public uses them.',
        ['Design tests for AI behaviour', 'Try to make models break their rules (red-teaming)', 'Report risks and help fix them']),
    'ai_policy_analyst': (
        'Researches the risks and benefits of AI and advises governments or organisations on rules and policies '
        'to manage them.',
        ['Research AI laws and risks', 'Write briefing notes and policy options', 'Consult experts and stakeholders']),
    'trust_safety_specialist': (
        'Protects the users of apps and online platforms from fraud, scams and harmful content by investigating '
        'cases and enforcing the platform\'s rules.',
        ['Review reported accounts and content', 'Investigate abuse, fraud and scam patterns', 'Apply and improve platform policies']),
    'ai_trainer': (
        'Teaches AI systems by writing, checking and correcting their answers, often using your own professional '
        'knowledge.',
        ['Write example questions and ideal answers', 'Rate and correct AI responses', 'Flag errors and unsafe answers']),
    'ai_adoption_lead': (
        'Helps an organisation start using AI tools well, by training staff, redesigning work and managing the change.',
        ['Train teams on tools like Copilot or ChatGPT', 'Find tasks AI can speed up', 'Track results and set safe-use guidelines']),
    'ml_research_scientist': (
        'Invents and tests new machine learning methods, and publishes or applies what works.',
        ['Design and run ML experiments', 'Read and write research papers', 'Turn research into working prototypes']),

    # Customer success, UX, product, marketing
    'customer_success_manager': (
        'Makes sure business customers get value from a product so they stay and grow, often at software companies.',
        ['Onboard and train new clients', 'Check in on account health', 'Solve problems and spot chances to grow']),
    'client_relations': (
        'Builds and keeps strong relationships with a company\'s key clients and makes sure their needs are met.',
        ['Meet and call clients regularly', 'Handle concerns and escalations', 'Find ways to grow the relationship']),
    'account_manager': (
        'Manages a set of client accounts, keeping clients happy and growing what they buy.',
        ['Meet clients and review their needs', 'Prepare proposals and renewals', 'Work with internal teams to deliver']),
    'ux_designer': (
        'Designs how apps and websites work and feel, based on research with real users.',
        ['Interview and test with users', 'Sketch wireframes and prototypes in Figma', 'Work with developers to build the design']),
    'product_owner': (
        'Decides what a software team builds next and makes sure each feature meets the business need.',
        ['Prioritise the team\'s backlog', 'Write and clarify user stories', 'Accept finished work and gather feedback']),
    'product_manager': (
        'Decides what a product should do, why it matters and what gets built first, based on user needs and '
        'business goals.',
        ['Talk to users and study the market', 'Set the roadmap and priorities',
         'Define success measures and work with engineering and design']),
    'product_marketing_manager': (
        'Explains a product to the market: who it\'s for, why it matters and how to sell it.',
        ['Research customers and competitors', 'Write product messaging and launch plans', 'Equip sales teams with materials']),
    'digital_marketing': (
        'Promotes a business online through ads, search, email and social media, and measures what works.',
        ['Run Google and Meta ad campaigns', 'Improve search rankings (SEO)', 'Track results in analytics']),
    'content_strategist': (
        'Plans and creates the content, such as articles, web pages and emails, that helps an organisation reach '
        'its audience.',
        ['Plan content calendars', 'Write and edit content', 'Measure what content performs best']),
    'social_media_manager': (
        'Runs an organisation\'s social media accounts, growing its audience and engagement.',
        ['Plan and post content', 'Reply to comments and messages', 'Track growth and engagement']),
    'internal_comms_specialist': (
        'Keeps staff informed and connected, so people understand what is changing and why.',
        ['Write staff news, leader messages and intranet pages', 'Run employee surveys and listening sessions',
         'Plan communications for changes and issues']),
    'issues_management_advisor': (
        'Spots problems that could hurt an organisation\'s reputation and plans how to respond before and '
        'during a crisis.',
        ['Monitor news and social media for emerging issues', 'Write briefing notes, key messages and holding statements',
         'Coordinate responses with leaders, legal and operations']),
    'community_manager': (
        'Builds and runs a community of members, customers or users, keeping people engaged and connected.',
        ['Plan events and conversations', 'Welcome members and answer questions',
         'Track engagement and report what members need']),
    'stakeholder_engagement_advisor': (
        'Builds relationships with the people and groups a project or organisation affects, and makes sure their '
        'views are heard.',
        ['Plan and run consultations and town halls', 'Meet partners, residents and community groups',
         'Write "what we heard" reports for decision makers']),
    'government_relations_advisor': (
        'Builds an organisation\'s relationships with government and helps it take part in decisions that '
        'affect it.',
        ['Track bills, regulations and government priorities', 'Write briefing notes and position papers',
         'Arrange and prepare meetings with officials']),
    'communications_advisor': (
        'Plans and writes how an organisation communicates with the public, media and staff.',
        ['Write news releases, web content and speeches', 'Handle media questions', 'Plan communications for projects and issues']),

    # HR, education, admin
    'hr_generalist': (
        'Handles a wide range of people matters at a company: hiring, onboarding, policies, employee relations '
        'and benefits.',
        ['Support hiring and onboarding', 'Advise managers on employee issues', 'Keep HR records and policies up to date']),
    'training_coordinator': (
        'Organises training programs so employees learn the skills they need.',
        ['Schedule courses and trainers', 'Track attendance and completion', 'Gather feedback and update materials']),
    'teacher_educator': (
        'Teaches children and teenagers in kindergarten to grade 12, following the provincial curriculum.',
        ['Plan and deliver lessons', 'Assess student work', 'Meet parents and support each learner']),
    'research_assistant': (
        'Supports researchers at universities, hospitals or institutes with data collection, analysis and reports.',
        ['Collect and organise research data', 'Run basic analysis', 'Help prepare reports and papers']),
    'office_manager': (
        'Keeps an office running smoothly: administration, suppliers, schedules and support for staff.',
        ['Manage supplies, vendors and budgets', 'Coordinate schedules and meetings', 'Support staff and new hires']),
    'executive_assistant': (
        'Supports a senior leader by managing their time, communications and priorities.',
        ['Manage calendars and travel', 'Prepare documents and briefings', 'Handle emails and follow-ups']),
    'data_entry_clerk': (
        'Enters, checks and organises information in a company\'s systems and supports daily office tasks.',
        ['Enter and update records', 'Check data for errors', 'Handle filing, emails and phones']),
    'grant_writer': (
        'Writes funding applications and proposals that help organisations win grants and contracts.',
        ['Research funding opportunities', 'Write and edit proposals', 'Track deadlines and report to funders']),

    # Legal
    'legal_assistant': (
        'Supports lawyers by preparing documents, organising files and handling client communication.',
        ['Prepare and format legal documents', 'Organise case files and deadlines', 'Communicate with clients and courts']),
    'paralegal': (
        'Does legal work under a lawyer\'s supervision, and in Ontario can be licensed to represent clients in '
        'some matters.',
        ['Research law and draft documents', 'Prepare court and tribunal filings', 'Interview clients and manage files']),
    'immigration_consultant': (
        'Advises and represents people applying to immigrate, study or work in Canada, and must be licensed by '
        'the College of Immigration and Citizenship Consultants (CICC) to do so.',
        ['Assess clients\' immigration options', 'Prepare and submit applications', 'Answer government requests on files']),

    # Projects, operations, supply chain
    'project_coordinator': (
        'Keeps projects organised and on schedule by tracking tasks, meetings and documents for the project manager.',
        ['Update project plans and trackers', 'Book meetings and take notes', 'Follow up on tasks and risks']),
    'technical_program_manager': (
        'Leads a group of related technical projects toward one goal, and keeps leaders informed about '
        'progress, risks and choices.',
        ['Plan roadmaps with leaders and technical teams', 'Track several projects and their risks at once',
         'Report progress and options to senior leaders']),
    'project_manager': (
        'Leads projects from start to finish, making sure they are delivered on time, on budget and to the right '
        'standard.',
        ['Plan scope, schedule and budget', 'Lead the team and remove blockers', 'Report progress and manage risks']),
    'operations_analyst': (
        'Studies how a business runs day to day and finds ways to make it faster, cheaper or better.',
        ['Analyse operational data', 'Map and improve processes', 'Report results to managers']),
    'supply_chain_coordinator': (
        'Makes sure materials and products are ordered, moved and delivered on time.',
        ['Place and track orders', 'Work with suppliers and carriers', 'Keep inventory records accurate']),
    'logistics_coordinator': (
        'Plans and tracks how goods are shipped and delivered.',
        ['Book shipments and carriers', 'Track deliveries and fix delays', 'Prepare shipping documents']),
    'procurement_officer': (
        'Buys the goods and services an organisation needs, following fair and open purchasing rules.',
        ['Prepare tenders and requests for proposal', 'Evaluate bids and negotiate contracts', 'Manage supplier relationships']),
    'safety_coordinator': (
        'Helps keep a workplace safe by running safety programs, inspections and training.',
        ['Inspect sites and fix hazards', 'Investigate incidents', 'Run safety training and keep records']),

    # Engineering
    'mechanical_engineer': (
        'Designs heating, cooling, plumbing, piping and other mechanical systems for buildings and industry, '
        'under a provincial engineering licence (P.Eng.).',
        ['Design and size HVAC and piping systems', 'Prepare drawings and equipment specifications',
         'Review installations and solve technical problems on site']),
    'civil_engineer': (
        'Designs roads, water, sewer and stormwater systems and land developments, under a provincial '
        'engineering licence (P.Eng.).',
        ['Design servicing, grading and drainage', 'Model water and stormwater flows',
         'Prepare drawings, get approvals and review construction']),
    'immigration_case_worker': (
        'Prepares immigration applications under a licensed consultant or lawyer, and keeps clients informed.',
        ['Collect and check client documents', 'Fill in forms and upload files to IRCC portals',
         'Track deadlines and update clients']),

    # Government & public sector
    'policy_analyst': (
        'Researches issues and advises government decision-makers on options, risks and impacts.',
        ['Research and analyse issues', 'Write briefing notes and recommendations', 'Consult stakeholders']),
    'program_officer': (
        'Runs a government or non-profit program day to day, from applications and funding to reporting on results.',
        ['Review applications and eligibility', 'Manage funding agreements', 'Track and report program results']),
    'monitoring_and_evaluation_officer': (
        'Checks whether a program is achieving what it set out to do, by collecting evidence on results and '
        'helping teams learn from it, sometimes called a monitoring, evaluation and learning role.',
        ['Set indicators and collect program data', 'Analyse results and write evaluation reports',
         'Share lessons with program teams and funders']),

    # Health, care & community (Banks, 2026-10-22)
    'registered_nurse': (
        'Provides direct nursing care to patients in hospitals, clinics and community settings, and must be '
        'registered with the provincial nursing regulator to practise.',
        ['Assess patients and plan their care', 'Give treatments and medicines and monitor recovery',
         'Record care and update patients, families and the care team']),
    'licensed_practical_nurse': (
        'Provides nursing care to patients with more stable and predictable health needs, and must be licensed '
        'with the provincial regulator to practise.',
        ['Check vital signs and monitor patients', 'Give medicines and dress wounds', 'Support patients with daily care and record changes']),
    'personal_support_worker': (
        'Supports people who need help with daily living because of age, illness or disability, in their homes, '
        'long-term care homes and hospitals, and is also called a health care aide in Alberta.',
        ['Help with bathing, dressing, eating and moving safely', 'Support light household tasks and meals',
         'Watch for changes in health or mood and report them']),
    'medical_laboratory_technologist': (
        'Runs laboratory tests on blood and other samples so doctors can diagnose and treat illness, a role '
        'regulated in most provinces.',
        ['Collect, prepare and test samples', 'Check test quality and maintain lab equipment', 'Record and release results for the care team']),
    'pharmacy_technician': (
        'Prepares and checks medicines in pharmacies and hospitals so pharmacists can counsel patients, and must '
        'be registered with the provincial pharmacy regulator to practise.',
        ['Prepare and label prescriptions', 'Check stock and manage medication orders', 'Enter patient and prescription details accurately']),
    'physiotherapist': (
        'Helps people restore movement and reduce pain after injury, illness or surgery, and must be registered '
        'with the provincial regulator to practise.',
        ['Assess movement, strength and pain', 'Build and guide treatment and exercise plans', 'Track progress and adjust treatment']),
    'social_worker': (
        'Helps individuals, families and communities deal with personal and social challenges and connect to '
        'support, and is registered with the provincial regulator in most provinces.',
        ['Meet clients and assess their needs', 'Connect people to benefits, housing and community services',
         'Support clients through crises and keep case records']),
    'mental_health_counsellor': (
        'Supports people dealing with stress, grief, relationships and mental health concerns through structured '
        'talking therapy, and is a regulated profession in some provinces.',
        ['Listen to clients and agree goals for counselling', 'Run one-to-one or group sessions',
         'Keep session notes and refer clients to other help when needed']),
    'early_childhood_educator': (
        'Cares for and teaches young children in childcare centres and preschools through play-based learning, and '
        'must be certified or registered under provincial childcare rules.',
        ['Plan play and learning activities', 'Supervise, feed and keep children safe', 'Share each child\'s progress with families']),
    'medical_office_assistant': (
        'Keeps a medical clinic running by handling patients, appointments and records at the front desk and '
        'behind the scenes.',
        ['Book appointments and greet patients', 'Update charts and handle referrals', 'Answer phones and manage clinic paperwork']),
    'paramedic': (
        'Provides emergency medical care at the scene of an illness or accident and on the way to hospital, and '
        'must be licensed or registered under provincial rules.',
        ['Respond to emergency calls and assess patients', 'Give emergency treatment and life support',
         'Transport patients and hand over care at hospital']),
    'settlement_worker': (
        'Helps newcomers settle in Canada by connecting them to housing, schools, language classes, benefits and '
        'community services.',
        ['Meet newcomers and assess what they need first', 'Help with forms, referrals and appointments',
         'Run information sessions and connect families to services']),
    'community_support_worker': (
        'Supports people facing barriers such as homelessness, disability or addiction to live safely and as '
        'independently as possible in the community.',
        ['Visit and check in on clients', 'Help with daily routines, appointments and goals', 'Record progress and work with other support services']),
    'employment_counsellor': (
        'Helps people find and keep work by advising on job search, training and career choices.',
        ['Meet clients to assess skills and goals', 'Help with resumes, applications and interviews', 'Connect clients to training and employers']),

    # Transport, warehousing & manufacturing
    'truck_driver': (
        'Drives commercial trucks to move goods between warehouses, businesses and customers, and needs the right '
        'class of licence for the vehicle driven.',
        ['Plan routes and check delivery papers', 'Inspect the truck before and after trips', 'Load, secure and deliver goods safely']),
    'warehouse_associate': (
        'Receives, stores, picks and ships goods in a warehouse or distribution centre.',
        ['Receive and check incoming goods', 'Pick, pack and label orders', 'Keep stock organised and the work area safe']),
    'forklift_operator': (
        'Moves heavy goods around warehouses, yards and factories using a forklift, a role that requires forklift '
        'training and certification.',
        ['Load, unload and stack goods', 'Move stock to the right storage or loading area', 'Inspect the forklift and follow safety rules']),
    'machine_operator': (
        'Runs and monitors machines that make or package products in a factory or production plant.',
        ['Set up and start machines', 'Watch production and fix simple faults', 'Check finished products for quality']),
    'manufacturing_quality_inspector': (
        'Checks products and parts during and after production to make sure they meet quality standards before '
        'they reach customers.',
        ['Inspect and measure products and parts', 'Record defects and report problems', 'Work with production teams to fix causes']),
    'production_supervisor': (
        'Leads a team on a production line or in a plant so output, quality and safety targets are met.',
        ['Assign work and train team members', 'Monitor output, quality and downtime', 'Solve problems and report results']),
    'dispatcher': (
        'Coordinates drivers, vehicles or service crews so pickups, deliveries and calls happen in the right order '
        'and on time.',
        ['Schedule and assign routes or jobs', 'Track vehicles and update customers', 'Rework the plan when delays happen']),

    # Retail, hospitality, sales & own business
    'cook': (
        'Prepares and cooks food in restaurants, institutions and catering kitchens to a set menu and standard.',
        ['Prepare ingredients and cook dishes', 'Follow recipes, portions and food safety rules', 'Keep the kitchen clean and organised']),
    'retail_sales_associate': (
        'Helps customers in a store, sells products and keeps the shop floor running.',
        ['Greet customers and answer questions', 'Handle payments, returns and exchanges', 'Restock shelves and keep displays tidy']),
    'store_manager': (
        'Runs a retail store, leading the team and taking responsibility for sales, stock, service and costs.',
        ['Schedule and coach store staff', 'Manage stock, displays and promotions', 'Handle customer issues and store reporting']),
    'sales_representative': (
        'Sells a company\'s products or services to businesses or consumers and looks after those customer '
        'relationships.',
        ['Find and contact potential customers', 'Present products and prepare quotes', 'Follow up and close sales']),
    'real_estate_agent': (
        'Helps clients buy, sell and rent property, and must be licensed with the provincial real estate regulator '
        'to trade in real estate.',
        ['Show properties and advise clients on the market', 'Prepare offers, listings and contracts', 'Negotiate between buyers and sellers']),
    'food_service_supervisor': (
        'Supervises staff in restaurants, cafes and food outlets so food, service and cleanliness standards are met.',
        ['Assign shifts and train staff', 'Check food quality and safety', 'Handle customer concerns and closing tasks']),
    'hotel_front_desk_agent': (
        'Welcomes hotel guests and handles check-ins, bookings and questions during their stay.',
        ['Check guests in and out', 'Handle bookings, payments and requests', 'Answer questions and resolve problems during a stay']),
    'security_guard': (
        'Protects people, buildings and property by monitoring sites and responding to incidents, and must be '
        'licensed under provincial rules.',
        ['Patrol sites and monitor cameras and alarms', 'Control access and check identification', 'Write incident reports and respond to emergencies']),
    'property_manager': (
        'Looks after residential or commercial properties for owners, dealing with tenants, maintenance and rent, '
        'and in Alberta must be licensed by the Real Estate Council of Alberta (RECA) to do so.',
        ['Show units and handle leases', 'Arrange repairs and inspections', 'Collect rent and handle tenant concerns']),
    'small_business_owner': (
        'Runs your own business, taking responsibility for customers, money, marketing and the work itself.',
        ['Serve customers and deliver the product or service', 'Manage money, pricing and records', 'Promote the business and plan growth']),

    # Science, environment & agriculture
    'laboratory_technician': (
        'Supports scientists and engineers by preparing samples, running routine tests and recording results in a '
        'laboratory.',
        ['Prepare samples and set up equipment', 'Run tests and record results carefully', 'Clean and maintain lab equipment']),
    'environmental_technician': (
        'Collects and tests samples from air, water and land and supports projects that protect the environment.',
        ['Collect samples on site', 'Test samples and record field data', 'Help prepare environmental reports']),
    'veterinary_technician': (
        'Supports veterinarians in caring for animals in clinics, shelters and farms by handling, testing and '
        'treating animals.',
        ['Handle and monitor animals during care', 'Run lab tests and take images', 'Help with treatment and explain care to owners']),
    'farm_supervisor': (
        'Supervises workers and daily work on a farm so crops or livestock are cared for and harvested on time.',
        ['Assign and supervise farm tasks', 'Check crops, livestock and equipment', 'Keep records and follow food safety rules']),
    'food_safety_specialist': (
        'Makes sure food is produced, stored and served safely by setting checks and training staff in food '
        'handling rules.',
        ['Inspect processes and records for food safety', 'Train staff in safe handling', 'Investigate problems and agree fixes']),
    'food_product_developer': (
        'Creates and improves food products, from the first recipe to factory production, so they taste right, '
        'last on the shelf and meet Canadian food rules.',
        ['Develop and test new recipes and formulas', 'Run trials on the production line',
         'Check labels, cost and shelf life with quality and regulatory teams']),
    'regulatory_affairs_associate': (
        'Makes sure products meet Health Canada and food safety rules before they reach customers, by checking '
        'labels, claims and records.',
        ['Check product labels and claims against Health Canada rules', 'Keep compliance records and prepare submissions',
         'Work with production and quality teams to fix problems']),

    # Creative, language & media
    'graphic_designer': (
        'Creates visual designs for brands, websites, publications and marketing materials.',
        ['Design layouts, logos and graphics', 'Prepare files for print and digital use', 'Revise designs based on feedback']),
    'videographer_video_editor': (
        'Films and edits video for organisations, events, marketing and online platforms.',
        ['Plan and film shoots', 'Edit footage, sound and captions', 'Deliver videos in the formats each platform needs']),
    'photographer': (
        'Takes and edits photographs for people, businesses, events and publications.',
        ['Plan and run photo shoots', 'Choose and edit the best images', 'Deliver galleries and manage bookings']),
    'translator_interpreter': (
        'Converts written documents or spoken conversation between languages so people and organisations can '
        'understand each other accurately.',
        ['Translate documents while keeping meaning and tone', 'Interpret in meetings, appointments or calls',
         'Check work carefully for accuracy']),
    'technical_writer': (
        'Writes clear instructions, manuals and help content that explain how to use a product, system or process.',
        ['Interview experts and test the product', 'Write and organise guides and help pages', 'Update content when products change']),

    # Business, admin, sales and built environment in existing sectors
    'bookkeeper': (
        'Keeps a business\'s day-to-day financial records accurate and up to date so accountants and owners can '
        'rely on them.',
        ['Record sales, expenses and payments', 'Reconcile bank accounts', 'Prepare simple reports and support tax filing']),
    'insurance_broker': (
        'Advises clients on insurance and arranges coverage with different insurers on their behalf, and must be '
        'licensed under provincial insurance rules.',
        ['Assess what cover a client needs', 'Compare policies and prepare quotes', 'Support clients when they claim or change cover']),
    'mortgage_agent': (
        'Helps clients find and arrange a home loan with lenders, and must be licensed under provincial mortgage '
        'rules to do this work.',
        ['Review a client\'s finances and goals', 'Compare lenders and prepare applications', 'Guide clients through approval and closing']),
    'recruiter': (
        'Finds, screens and presents candidates for jobs on behalf of an employer or staffing agency.',
        ['Write and post job openings', 'Screen applications and interview candidates', 'Coordinate offers and follow up with hiring managers']),
    'receptionist': (
        'Welcomes visitors and handles calls, messages and basic administration for an office, clinic or business.',
        ['Greet visitors and answer phones', 'Book appointments and manage messages', 'Handle mail, filing and data entry']),
    'facilities_manager': (
        'Looks after a building\'s services, maintenance and safety so the people who use it can work without '
        'disruption.',
        ['Plan maintenance and repairs', 'Manage cleaners, contractors and building services', 'Check safety, budgets and building systems']),
    'architect': (
        'Designs buildings and prepares the drawings to build them at architecture firms, and becoming a licensed '
        'architect needs registration with the provincial association (the AAA in Alberta).',
        ['Meet clients and develop designs', 'Produce drawings and check them against building codes',
         'Visit sites and work with engineers and builders']),
    'urban_planner': (
        'Plans how land, housing, transport and public spaces in towns and cities should develop and be used.',
        ['Study data, maps and community input', 'Review development proposals against plans and rules',
         'Write reports and present recommendations']),

    # Licensed paths and work while you qualify (Banks, 2026-10-22)
    'physician': (
        'Diagnoses and treats illness and injury, and doctors trained abroad must pass Canadian exams and be licensed '
        'by the provincial college of physicians before they can practise.',
        ['Assess and examine patients', 'Diagnose, prescribe and plan treatment', 'Record care and refer to specialists']),
    'pharmacist': (
        'Checks prescriptions, advises patients and other health workers on medicines, and must pass Canadian exams and '
        'register with the provincial pharmacy regulator to practise.',
        ['Check and approve prescriptions', 'Counsel patients on how to take medicines safely',
         'Review medication plans with doctors and nurses']),
    'pharmacy_assistant': (
        'Supports pharmacists and pharmacy technicians by handling prescriptions, customers, stock and billing, a role '
        'that needs no licence in Alberta.',
        ['Take in prescriptions and enter patient details', 'Serve customers and process payments and insurance',
         'Receive orders and keep shelves stocked']),
    'clinical_research_coordinator': (
        'Runs the day-to-day work of medical research studies and clinical trials, from enrolling patients to keeping '
        'study records accurate.',
        ['Explain studies to patients and collect consent', 'Schedule study visits and collect data',
         'Keep study documents ready for review']),
    'drug_safety_associate': (
        'Collects and reviews reports of side effects from medicines so companies and regulators can keep drugs safe.',
        ['Review and enter side-effect reports', 'Code medical terms and check case details',
         'Prepare reports for regulators']),
    'medical_lab_assistant': (
        'Collects and prepares blood and other samples for testing and keeps specimens moving through the lab.',
        ['Draw blood and collect samples', 'Label, sort and prepare specimens', 'Enter data and follow safety rules']),
    'rehab_assistant': (
        'Helps patients carry out exercise and recovery plans under the direction of a physiotherapist or other '
        'rehabilitation professional.',
        ['Guide patients through exercises', 'Set up equipment and help patients move safely',
         'Record progress for the therapist']),
    'veterinary_assistant': (
        'Helps veterinary teams care for animals and keep a clinic running, from handling animals to cleaning and '
        'reception.',
        ['Hold and care for animals during treatment', 'Clean kennels, rooms and equipment', 'Greet clients and book appointments']),
}


def info_for(job_id):
    """{'summary', 'day_to_day'} for a role: the database copy (editable in admin) first,
    then this file, so saved reports show summaries without being re-scored."""
    from .models import JobTitle
    row = JobTitle.objects.filter(id=job_id).values('summary', 'day_to_day').first() or {}
    summary, day = ROLE_INFO.get(job_id, ('', []))
    # field by field, so an admin edit to one field never blanks the other
    return {'summary': row.get('summary') or summary, 'day_to_day': row.get('day_to_day') or day}

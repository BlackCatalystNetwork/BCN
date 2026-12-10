"""Roles outside finance, tech and desk work (Banks, 2026-10-22): health and care, community and
settlement work, transport and manufacturing, retail, hospitality and sales, science and agriculture,
creative and language work, and running your own business. Skilled trades stay out (BCN_MASTER).

seed_jobs adds these to its JOBS list. Their summaries live in role_summaries.ROLE_INFO.
Regulated roles: provincial rules vary; Alberta bodies are named because the test run starts there.
"""

ITC_NOTE = ('Internationally trained? Your regulator assesses your education first, and may ask for '
            'bridging courses or exams before you can work under the protected title.')

LANE_JOBS = [
    # ── Health, Care & Community ──
    {'id': 'registered_nurse', 'sector': 'health_community', 'title': 'Registered Nurse (RN)', 'tier': 2,
     'core_skills': ['Patient assessment', 'Care planning', 'Medication administration', 'Clinical documentation',
                     'Infection prevention and control'],
     'supporting_skills': ['Electronic health records', 'Patient education', 'Teamwork'],
     'missing_certifications': ['RN registration (CRNA in Alberta, via NNAS and the NCLEX-RN)'],
     'terminology_gap': '"Nursing Officer" or "Staff Nurse" abroad = "Registered Nurse" in Canada. ' + ITC_NOTE,
     'recommended_actions': ['Start your NNAS (National Nursing Assessment Service) application',
                             'Register with the College of Registered Nurses of Alberta (CRNA) and prepare for the NCLEX-RN',
                             'While you wait, work as a health care aide to gain Canadian care experience'],
     'max_score_without_cert': 70},

    {'id': 'licensed_practical_nurse', 'sector': 'health_community', 'title': 'Licensed Practical Nurse (LPN)',
     'tier': 2,
     'core_skills': ['Vital signs monitoring', 'Medication administration', 'Wound care', 'Clinical documentation',
                     'Patient care'],
     'supporting_skills': ['Infection prevention and control', 'Patient education', 'Teamwork'],
     'missing_certifications': ['LPN licence (CLPNA in Alberta)'],
     'terminology_gap': '"Enrolled Nurse" or "Auxiliary Nurse" abroad may map to Licensed Practical Nurse in '
                        'Canada. ' + ITC_NOTE,
     'recommended_actions': ['Apply to the College of Licensed Practical Nurses of Alberta (CLPNA) for assessment',
                             'Prepare for the national practical nurse exam',
                             'Gain Canadian experience as a health care aide meanwhile'],
     'max_score_without_cert': 70},

    {'id': 'personal_support_worker', 'sector': 'health_community',
     'title': 'Personal Support Worker / Health Care Aide', 'tier': 1,
     'core_skills': ['Personal care', 'Safe patient handling', 'Patient care', 'Observation and reporting',
                     'Compassionate communication'],
     'supporting_skills': ['Meal preparation', 'First aid and CPR', 'Dementia care'],
     'missing_certifications': ['Health Care Aide certificate (Alberta) (preferred)', 'First aid and CPR (preferred)'],
     'terminology_gap': 'Called "Health Care Aide" (HCA) in Alberta and "Personal Support Worker" (PSW) in Ontario. '
                        '"Caregiver", "Care Assistant" or "Nursing Assistant" experience abroad fits here.',
     'recommended_actions': ['Get first aid and CPR certification', 'Look at Alberta Health Care Aide certificate programs',
                             'Apply to home care agencies and long-term care homes'],
     'max_score_without_cert': 85},

    {'id': 'medical_laboratory_technologist', 'sector': 'health_community',
     'title': 'Medical Laboratory Technologist', 'tier': 2,
     'core_skills': ['Specimen processing', 'Laboratory testing', 'Quality control', 'Laboratory safety',
                     'Results reporting'],
     'supporting_skills': ['Laboratory information systems', 'Microscopy', 'Phlebotomy'],
     'missing_certifications': ['CSMLS certification and provincial registration'],
     'terminology_gap': '"Medical Laboratory Scientist" in Nigeria = "Medical Laboratory Technologist" (MLT) in '
                        'Canada. ' + ITC_NOTE,
     'recommended_actions': ['Apply to CSMLS for a prior learning assessment', 'Prepare for the CSMLS certification exam',
                             'Consider medical laboratory assistant roles while you qualify'],
     'max_score_without_cert': 70},

    {'id': 'pharmacy_technician', 'sector': 'health_community', 'title': 'Pharmacy Technician', 'tier': 2,
     'core_skills': ['Prescription processing', 'Medication dispensing', 'Inventory management', 'Attention to detail',
                     'Pharmacy software'],
     'supporting_skills': ['Patient service', 'Compounding', 'Insurance billing'],
     'missing_certifications': ['PEBC qualifying exam and registration (Alberta College of Pharmacy)'],
     'terminology_gap': 'Pharmacists trained abroad often work as Pharmacy Technicians or Assistants while they '
                        'complete pharmacist licensing. ' + ITC_NOTE,
     'recommended_actions': ['Check the PEBC (Pharmacy Examining Board of Canada) pathway for technicians',
                             'Register with the Alberta College of Pharmacy once eligible',
                             'Apply for pharmacy assistant roles to gain Canadian experience'],
     'max_score_without_cert': 70},

    {'id': 'physiotherapist', 'sector': 'health_community', 'title': 'Physiotherapist', 'tier': 2,
     'core_skills': ['Movement assessment', 'Treatment planning', 'Therapeutic exercise', 'Manual therapy',
                     'Clinical documentation'],
     'supporting_skills': ['Patient education', 'Rehabilitation', 'Teamwork'],
     'missing_certifications': ['Physiotherapy registration (Physiotherapy Alberta, after CAPR assessment)'],
     'terminology_gap': 'Same title in Canada. While you qualify, "Physiotherapy Assistant" or "Rehabilitation '
                        'Assistant" roles count as relevant experience. ' + ITC_NOTE,
     'recommended_actions': ['Apply to CAPR (Canadian Alliance of Physiotherapy Regulators) for credential assessment',
                             'Prepare for the CAPR exam', 'Work as a physiotherapy or rehab assistant meanwhile'],
     'max_score_without_cert': 70},

    {'id': 'social_worker', 'sector': 'health_community', 'title': 'Social Worker', 'tier': 2,
     'core_skills': ['Needs assessment', 'Case management', 'Crisis intervention', 'Community resources',
                     'Case notes'],
     'supporting_skills': ['Trauma-informed practice', 'Advocacy', 'Cultural competence'],
     'missing_certifications': ['Social work registration (ACSW in Alberta)'],
     'terminology_gap': '"Social Welfare Officer" abroad = "Social Worker" in Canada. Without registration, '
                        '"Community Support Worker" and "Case Worker" roles are open. ' + ITC_NOTE,
     'recommended_actions': ['Apply to the Alberta College of Social Workers (ACSW) for assessment',
                             'Take a short trauma-informed practice course',
                             'Apply for case worker or community support roles meanwhile'],
     'max_score_without_cert': 70},

    {'id': 'mental_health_counsellor', 'sector': 'health_community', 'title': 'Mental Health Counsellor', 'tier': 2,
     'core_skills': ['Counselling', 'Active listening', 'Treatment planning', 'Crisis intervention', 'Case notes'],
     'supporting_skills': ['Group facilitation', 'Trauma-informed practice', 'Cultural competence'],
     'missing_certifications': ['Canadian Certified Counsellor, CCC (preferred)'],
     'terminology_gap': 'Rules vary by province: in Ontario this work is regulated by the College of Registered '
                        'Psychotherapists, so check your province\'s rules. Employers often ask for a counselling '
                        'master\'s degree.',
     'recommended_actions': ['Check the Canadian Certified Counsellor (CCC) requirements with the CCPA',
                             'Take a trauma-informed practice course', 'Volunteer with a distress or support line'],
     'max_score_without_cert': 85},

    {'id': 'early_childhood_educator', 'sector': 'health_community', 'title': 'Early Childhood Educator', 'tier': 1,
     'core_skills': ['Child development', 'Play-based learning', 'Child supervision and safety', 'Lesson planning',
                     'Parent communication'],
     'supporting_skills': ['First aid and CPR', 'Observation and reporting', 'Inclusive practice'],
     'missing_certifications': ['Alberta child care staff certification'],
     'terminology_gap': '"Nursery Teacher", "Creche Teacher" or "Kindergarten Teacher" abroad = "Early Childhood '
                        'Educator" (ECE) in Canada.',
     'recommended_actions': ['Apply for Alberta child care staff certification (an orientation course gets you started)',
                             'Get first aid and CPR certification', 'Apply to licensed daycares and preschools'],
     'max_score_without_cert': 70},

    {'id': 'medical_office_assistant', 'sector': 'health_community', 'title': 'Medical Office Assistant', 'tier': 1,
     'core_skills': ['Patient scheduling', 'Medical terminology', 'Electronic health records', 'Customer service',
                     'Data entry'],
     'supporting_skills': ['Medical billing', 'Confidentiality', 'Microsoft Office'],
     'missing_certifications': [],
     'terminology_gap': '"Medical Records Officer", "Health Records Officer" or "Medical Secretary" abroad = '
                        '"Medical Office Assistant" or "Unit Clerk" in Canada.',
     'recommended_actions': ['Take a short medical terminology course', 'Learn a clinic records system',
                             'Apply to family clinics and specialist offices'],
     'max_score_without_cert': 100},

    {'id': 'paramedic', 'sector': 'health_community', 'title': 'Paramedic', 'tier': 2,
     'core_skills': ['Emergency patient assessment', 'Basic life support', 'Emergency treatment', 'Patient transport',
                     'Clinical documentation'],
     'supporting_skills': ['Crisis communication', 'Teamwork', 'Driving under pressure'],
     'missing_certifications': ['Paramedic registration (Alberta College of Paramedics)'],
     'terminology_gap': '"EMT" abroad maps to "Emergency Medical Responder" or "Primary Care Paramedic" in Canada. '
                        + ITC_NOTE,
     'recommended_actions': ['Apply to the Alberta College of Paramedics for assessment',
                             'Keep first aid, CPR and BLS current', 'Look at Primary Care Paramedic bridging programs'],
     'max_score_without_cert': 70},

    {'id': 'settlement_worker', 'sector': 'health_community', 'title': 'Settlement Worker', 'tier': 1,
     'core_skills': ['Needs assessment', 'Community resources', 'Case management', 'Cross-cultural communication',
                     'Information sessions'],
     'supporting_skills': ['Languages other than English', 'Form filling support', 'Referrals'],
     'missing_certifications': [],
     'terminology_gap': 'Your own newcomer journey and languages count as experience. Postings say "Settlement '
                        'Worker", "Settlement Counsellor" or "Newcomer Support Worker".',
     'recommended_actions': ['Volunteer with a local settlement agency', 'Learn the main newcomer services in your city',
                             'Highlight the languages you speak on your resume'],
     'max_score_without_cert': 100},

    {'id': 'community_support_worker', 'sector': 'health_community', 'title': 'Community Support Worker', 'tier': 1,
     'core_skills': ['Client support', 'Case notes', 'Crisis intervention', 'Community resources',
                     'Compassionate communication'],
     'supporting_skills': ['Mental health first aid', 'Trauma-informed practice', 'First aid and CPR'],
     'missing_certifications': ['First aid and CPR (preferred)'],
     'terminology_gap': '"Community Development Officer" or NGO field-officer experience abroad fits. Postings say '
                        '"Community Support Worker", "Outreach Worker" or "Disability Support Worker".',
     'recommended_actions': ['Take Mental Health First Aid', 'Get first aid and CPR certification',
                             'Apply to non-profits, shelters and disability services'],
     'max_score_without_cert': 85},

    {'id': 'employment_counsellor', 'sector': 'health_community', 'title': 'Employment Counsellor', 'tier': 3,
     'core_skills': ['Career coaching', 'Resume writing', 'Interview preparation', 'Needs assessment',
                     'Employer relations'],
     'supporting_skills': ['Labour market research', 'Group facilitation', 'Case notes'],
     'missing_certifications': ['Certified Career Development Professional, CCDP (preferred)'],
     'terminology_gap': 'HR, recruitment and teaching experience abroad all transfer. Postings say "Employment '
                        'Counsellor", "Career Advisor" or "Job Developer".',
     'recommended_actions': ['Look at the Canadian career development certification (CCDP)',
                             'Learn the Canadian resume and interview style', 'Apply to employment and settlement agencies'],
     'max_score_without_cert': 85},

    # ── Transport, Warehousing & Manufacturing ──
    {'id': 'truck_driver', 'sector': 'transport_manufacturing', 'title': 'Truck Driver', 'tier': 2,
     'core_skills': ['Commercial driving', 'Pre-trip inspection', 'Route planning', 'Load securement', 'Logbook'],
     'supporting_skills': ['Customer service', 'Defensive driving', 'GPS navigation'],
     'missing_certifications': ['Class 1 licence with MELT training (Alberta)'],
     'terminology_gap': 'A foreign heavy-vehicle licence usually doesn\'t transfer. In Alberta, long-haul trucks need '
                        'a Class 1 licence, which starts with Mandatory Entry-Level Training (MELT).',
     'recommended_actions': ['Get your Alberta Class 5 driver\'s licence first', 'Enrol in MELT for Class 1',
                             'Look at local delivery roles (Class 5) while you train'],
     'max_score_without_cert': 70},

    {'id': 'warehouse_associate', 'sector': 'transport_manufacturing', 'title': 'Warehouse Associate', 'tier': 1,
     'core_skills': ['Order picking', 'Shipping and receiving', 'Inventory management', 'Workplace safety',
                     'Physical stamina'],
     'supporting_skills': ['Handheld scanners', 'Forklift operation', 'Teamwork'],
     'missing_certifications': [],
     'terminology_gap': 'Postings say "Warehouse Associate", "Material Handler" or "Picker Packer". Storekeeping '
                        'experience abroad fits; inventory control leads to coordinator roles.',
     'recommended_actions': ['Get forklift certification to widen your options', 'Learn basic WHMIS safety (often free)',
                             'Apply to distribution centres and staffing agencies'],
     'max_score_without_cert': 100},

    {'id': 'forklift_operator', 'sector': 'transport_manufacturing', 'title': 'Forklift Operator', 'tier': 1,
     'core_skills': ['Forklift operation', 'Load handling', 'Workplace safety', 'Equipment inspection',
                     'Shipping and receiving'],
     'supporting_skills': ['Inventory management', 'Handheld scanners', 'Teamwork'],
     'missing_certifications': ['Forklift operator training certificate'],
     'terminology_gap': 'Experience abroad helps, but Canadian employers ask for a forklift training certificate '
                        'from a recognised local course.',
     'recommended_actions': ['Take a forklift operator course (usually one day)', 'Learn WHMIS safety basics',
                             'Apply to warehouses, yards and factories'],
     'max_score_without_cert': 70},

    {'id': 'machine_operator', 'sector': 'transport_manufacturing', 'title': 'Machine Operator', 'tier': 1,
     'core_skills': ['Machine setup', 'Production monitoring', 'Quality checks', 'Workplace safety',
                     'Basic troubleshooting'],
     'supporting_skills': ['Reading work orders', 'Measuring tools', 'Teamwork'],
     'missing_certifications': [],
     'terminology_gap': 'Postings say "Machine Operator", "Production Operator" or "Production Worker". Factory '
                        'or plant experience abroad fits.',
     'recommended_actions': ['Learn WHMIS safety basics', 'Highlight any machine or plant experience by name',
                             'Apply to manufacturers and staffing agencies'],
     'max_score_without_cert': 100},

    {'id': 'manufacturing_quality_inspector', 'sector': 'transport_manufacturing',
     'title': 'Quality Control Inspector (Manufacturing)', 'tier': 3,
     'core_skills': ['Product inspection', 'Measuring tools', 'Quality standards', 'Defect reporting',
                     'Attention to detail'],
     'supporting_skills': ['ISO 9001', 'Root cause analysis', 'Reading drawings'],
     'missing_certifications': [],
     'terminology_gap': '"Quality Control Officer" or "QC Analyst" in a factory abroad = "Quality Control Inspector" '
                        'or "Quality Technician" in Canada.',
     'recommended_actions': ['Learn ISO 9001 basics (free introductions online)', 'Practise with calipers and gauges',
                             'Apply to manufacturers and food plants'],
     'max_score_without_cert': 100},

    {'id': 'production_supervisor', 'sector': 'transport_manufacturing', 'title': 'Production Supervisor', 'tier': 3,
     'core_skills': ['Team leadership', 'Production planning', 'Quality standards', 'Workplace safety',
                     'Performance reporting'],
     'supporting_skills': ['Lean manufacturing', 'Root cause analysis', 'Scheduling'],
     'missing_certifications': [],
     'terminology_gap': '"Production Manager" or "Production Officer" abroad often maps to "Production Supervisor" '
                        'or "Shift Supervisor" in Canada at first.',
     'recommended_actions': ['Learn Lean or Six Sigma basics (Yellow Belt)', 'Learn Canadian workplace safety rules',
                             'Apply to manufacturers and food plants'],
     'max_score_without_cert': 100},

    {'id': 'dispatcher', 'sector': 'transport_manufacturing', 'title': 'Dispatcher', 'tier': 1,
     'core_skills': ['Scheduling', 'Route planning', 'Radio and phone communication', 'Problem solving',
                     'Dispatch software'],
     'supporting_skills': ['Customer service', 'GPS tracking', 'Data entry'],
     'missing_certifications': [],
     'terminology_gap': 'Postings say "Dispatcher", "Fleet Coordinator" or "Logistics Dispatcher". Transport, '
                        'logistics or call-centre experience abroad fits.',
     'recommended_actions': ['Learn a fleet or dispatch software from free demos', 'Highlight calm-under-pressure examples',
                             'Apply to trucking, courier and service companies'],
     'max_score_without_cert': 100},

    # ── Retail, Hospitality, Sales & Own Business ──
    {'id': 'cook', 'sector': 'retail_hospitality', 'title': 'Cook', 'tier': 1,
     'core_skills': ['Food preparation', 'Cooking techniques', 'Food safety', 'Kitchen hygiene', 'Recipe following'],
     'supporting_skills': ['Menu planning', 'Inventory management', 'Teamwork'],
     'missing_certifications': ['Food handler certificate (preferred)'],
     'terminology_gap': '"Chef" abroad may start as "Line Cook" or "Cook" in Canada; Red Seal certification is the '
                        'long-term path.',
     'recommended_actions': ['Get a food handler or food safety certificate', 'Learn Canadian kitchen terms and stations',
                             'Apply to restaurants, hotels, hospitals and caterers'],
     'max_score_without_cert': 85},

    {'id': 'retail_sales_associate', 'sector': 'retail_hospitality', 'title': 'Retail Sales Associate', 'tier': 1,
     'core_skills': ['Customer service', 'Point of sale', 'Product knowledge', 'Merchandising', 'Cash handling'],
     'supporting_skills': ['Upselling', 'Inventory management', 'Teamwork'],
     'missing_certifications': [],
     'terminology_gap': '"Sales Attendant" or "Shop Attendant" abroad = "Retail Sales Associate" in Canada.',
     'recommended_actions': ['Apply for seasonal roles (they often turn permanent)', 'Show customer service examples',
                             'Ask about management training programs'],
     'max_score_without_cert': 100},

    {'id': 'store_manager', 'sector': 'retail_hospitality', 'title': 'Store Manager', 'tier': 3,
     'core_skills': ['Team leadership', 'Sales targets', 'Inventory management', 'Scheduling', 'Customer service'],
     'supporting_skills': ['Merchandising', 'Loss prevention', 'Budgeting'],
     'missing_certifications': [],
     'terminology_gap': '"Shop Manager" or "Branch Manager" in retail abroad = "Store Manager" or "Assistant Store '
                        'Manager" in Canada, often a first step.',
     'recommended_actions': ['Apply for assistant manager roles first', 'Show results with numbers (sales, team size)',
                             'Learn Canadian employment standards basics'],
     'max_score_without_cert': 100},

    {'id': 'sales_representative', 'sector': 'retail_hospitality', 'title': 'Sales Representative', 'tier': 3,
     'core_skills': ['Prospecting', 'Sales presentations', 'Negotiation', 'CRM software', 'Closing sales'],
     'supporting_skills': ['Relationship building', 'Product knowledge', 'Sales targets'],
     'missing_certifications': [],
     'terminology_gap': '"Sales Executive", "Sales Officer" or "Marketer" (sales) abroad = "Sales Representative" or '
                        '"Account Executive" in Canada.',
     'recommended_actions': ['Learn HubSpot CRM (free course)', 'Show past sales results with numbers',
                             'Apply to B2B, telecom and distribution companies'],
     'max_score_without_cert': 100},

    {'id': 'real_estate_agent', 'sector': 'retail_hospitality', 'title': 'Real Estate Agent', 'tier': 2,
     'core_skills': ['Property showings', 'Negotiation', 'Contract preparation', 'Market analysis',
                     'Relationship building'],
     'supporting_skills': ['CRM software', 'Marketing', 'Customer service'],
     'missing_certifications': ['Real estate licence (RECA in Alberta)'],
     'terminology_gap': '"Estate Agent" or "Realtor" abroad needs a provincial licence to trade in Canada. In Alberta '
                        'the regulator is the Real Estate Council of Alberta (RECA).',
     'recommended_actions': ['Take the RECA real estate licensing course and exam', 'Join a brokerage for mentoring',
                             'Build a local network before you list'],
     'max_score_without_cert': 70},

    {'id': 'food_service_supervisor', 'sector': 'retail_hospitality', 'title': 'Food Service Supervisor', 'tier': 1,
     'core_skills': ['Team leadership', 'Food safety', 'Scheduling', 'Customer service', 'Cash handling'],
     'supporting_skills': ['Inventory management', 'Training staff', 'Opening and closing duties'],
     'missing_certifications': ['Food handler certificate (preferred)'],
     'terminology_gap': '"Restaurant Supervisor" or "Catering Supervisor" abroad = "Food Service Supervisor" in '
                        'Canada.',
     'recommended_actions': ['Get a food handler or food safety certificate', 'Show team and shift-leading examples',
                             'Apply to restaurants, cafes, hospitals and campuses'],
     'max_score_without_cert': 85},

    {'id': 'hotel_front_desk_agent', 'sector': 'retail_hospitality', 'title': 'Hotel Front Desk Agent', 'tier': 1,
     'core_skills': ['Guest check-in', 'Reservations', 'Customer service', 'Cash handling', 'Problem solving'],
     'supporting_skills': ['Hotel software', 'Languages other than English', 'Phone etiquette'],
     'missing_certifications': [],
     'terminology_gap': '"Front Office Officer" or "Hotel Receptionist" abroad = "Front Desk Agent" or "Guest '
                        'Services Agent" in Canada.',
     'recommended_actions': ['Highlight languages you speak', 'Learn a hotel booking system from free demos',
                             'Apply to hotels; night and weekend shifts are a common way in'],
     'max_score_without_cert': 100},

    {'id': 'security_guard', 'sector': 'retail_hospitality', 'title': 'Security Guard', 'tier': 1,
     'core_skills': ['Patrolling', 'Access control', 'Incident reporting', 'Emergency response', 'Observation'],
     'supporting_skills': ['CCTV monitoring', 'Customer service', 'First aid and CPR'],
     'missing_certifications': ['Security licence (Alberta Basic Security Training)'],
     'terminology_gap': 'Military, police or security experience abroad helps, but you need a provincial licence. '
                        'In Alberta that starts with Alberta Basic Security Training (ABST).',
     'recommended_actions': ['Complete Alberta Basic Security Training (ABST)', 'Apply for your security licence',
                             'Get first aid and CPR certification'],
     'max_score_without_cert': 70},

    {'id': 'property_manager', 'sector': 'retail_hospitality', 'title': 'Property Manager', 'tier': 3,
     'core_skills': ['Tenant relations', 'Lease administration', 'Maintenance coordination', 'Rent collection',
                     'Property inspections'],
     'supporting_skills': ['Budgeting', 'Property management software', 'Customer service'],
     'missing_certifications': ['Property management licence (RECA in Alberta)'],
     'terminology_gap': '"Estate Manager" or "Facility Manager" for residences abroad = "Property Manager" in Canada. '
                        'In Alberta, managing rentals for owners needs a RECA licence; leasing or assistant roles are a '
                        'way in.',
     'recommended_actions': ['Look at the RECA property management licensing course',
                             'Learn Alberta residential tenancy basics', 'Apply for leasing consultant or assistant property manager roles'],
     'max_score_without_cert': 70},

    {'id': 'small_business_owner', 'sector': 'retail_hospitality', 'title': 'Small Business Owner', 'tier': 3,
     'core_skills': ['Customer service', 'Bookkeeping', 'Marketing', 'Pricing', 'Business planning'],
     'supporting_skills': ['Sales', 'Social media', 'Supplier management'],
     'missing_certifications': [],
     'terminology_gap': 'Running your own business abroad is real experience. On a Canadian resume, list it as '
                        '"Owner" or "Founder" with results, and it also fits sales, operations and store manager roles.',
     'recommended_actions': ['Register your business name in your province', 'Learn GST/HST basics for small business',
                             'Look at newcomer entrepreneur programs and business advisors in your city'],
     'max_score_without_cert': 100},

    # ── Science, Environment & Agriculture ──
    {'id': 'laboratory_technician', 'sector': 'science_agriculture', 'title': 'Laboratory Technician', 'tier': 3,
     'core_skills': ['Sample preparation', 'Laboratory testing', 'Laboratory safety', 'Results recording',
                     'Equipment maintenance'],
     'supporting_skills': ['Quality control', 'Chemistry', 'Microsoft Office'],
     'missing_certifications': [],
     'terminology_gap': '"Laboratory Scientist" or "Lab Officer" in industry or universities abroad = "Laboratory '
                        'Technician" or "Lab Analyst" in Canada.',
     'recommended_actions': ['Learn WHMIS safety basics', 'Highlight the tests and instruments you\'ve used by name',
                             'Apply to labs in food, environment, oil and gas and universities'],
     'max_score_without_cert': 100},

    {'id': 'environmental_technician', 'sector': 'science_agriculture', 'title': 'Environmental Technician', 'tier': 3,
     'core_skills': ['Field sampling', 'Environmental monitoring', 'Data recording', 'Laboratory testing',
                     'Health and safety'],
     'supporting_skills': ['GIS', 'Report writing', 'Environmental regulations'],
     'missing_certifications': ['ECO Canada EPt certification (preferred)'],
     'terminology_gap': '"Environmental Officer" or "Environmental Scientist" abroad often starts as "Environmental '
                        'Technician" or "Field Technician" in Canada.',
     'recommended_actions': ['Look at ECO Canada\'s Environmental Professional in training (EPt) certification',
                             'Learn basic GIS (free QGIS)', 'Apply to environmental consulting firms'],
     'max_score_without_cert': 85},

    {'id': 'veterinary_technician', 'sector': 'science_agriculture', 'title': 'Veterinary Technologist', 'tier': 2,
     'core_skills': ['Animal handling', 'Animal care', 'Laboratory testing', 'Surgical assistance',
                     'Client communication'],
     'supporting_skills': ['Radiography', 'Anaesthesia monitoring', 'Record keeping'],
     'missing_certifications': ['Registration as a veterinary technologist (ABVMA in Alberta)'],
     'terminology_gap': 'Veterinarians trained abroad often work as veterinary technologists or assistants while '
                        'they complete veterinary licensing. ' + ITC_NOTE,
     'recommended_actions': ['Check the Alberta Veterinary Medical Association (ABVMA) registration steps',
                             'Look at the VTNE exam for technologists', 'Apply as a veterinary assistant meanwhile'],
     'max_score_without_cert': 70},

    {'id': 'farm_supervisor', 'sector': 'science_agriculture', 'title': 'Farm Supervisor', 'tier': 3,
     'core_skills': ['Crop or livestock management', 'Team supervision', 'Equipment operation', 'Record keeping',
                     'Food safety'],
     'supporting_skills': ['Agronomy', 'Animal health', 'Scheduling'],
     'missing_certifications': [],
     'terminology_gap': '"Farm Manager" or "Agricultural Officer" abroad = "Farm Supervisor" or "Farm Manager" in '
                        'Canada.',
     'recommended_actions': ['Learn Canadian farm safety basics', 'Get the right class of driver\'s licence for farm vehicles',
                             'Apply to farms, greenhouses and agri-food companies'],
     'max_score_without_cert': 100},

    {'id': 'food_safety_specialist', 'sector': 'science_agriculture', 'title': 'Food Safety / Quality Specialist',
     'tier': 3,
     'core_skills': ['HACCP', 'Food safety', 'Quality audits', 'Staff training', 'Record keeping'],
     'supporting_skills': ['Root cause analysis', 'Sanitation programs', 'Microbiology basics'],
     'missing_certifications': ['HACCP certification (preferred)'],
     'terminology_gap': '"Quality Assurance Officer" in a food company abroad = "Food Safety Coordinator" or "QA '
                        'Technician" in Canada. Employers follow CFIA rules.',
     'recommended_actions': ['Take a HACCP certification course', 'Learn Canadian Food Inspection Agency (CFIA) basics',
                             'Apply to food processors and plants'],
     'max_score_without_cert': 85},

    # Regulatory work outside finance (Banks, 2026-12-09: a tester whose Health Canada NHP and food
    # protein-claim compliance work had no lane, so the matcher read it as finance compliance).
    # No market-scan entry yet: the October 2026 scan covered the 49 lanes then seeded.
    {'id': 'regulatory_affairs_associate', 'sector': 'science_agriculture',
     'title': 'Regulatory Affairs Associate', 'tier': 3,
     'core_skills': ['Regulatory compliance', 'HACCP', 'Food safety', 'Quality audits', 'Record keeping'],
     'supporting_skills': ['Root cause analysis', 'Report writing', 'Stakeholder communication'],
     'missing_certifications': [],
     'terminology_gap': '"Regulatory Affairs Officer" abroad = "Regulatory Affairs Associate" in Canada. '
                        'Health Canada Natural Health Product (NHP) and food labelling work fits here; '
                        'financial compliance work maps to Compliance Officer instead.',
     'recommended_actions': ['Learn Health Canada NHP and food labelling rules from the Health Canada guidance pages',
                             'Take a HACCP certification course',
                             'Apply to food, natural health product and pharmaceutical manufacturers'],
     'max_score_without_cert': 100},

    # ── Creative, Language & Media ──
    {'id': 'graphic_designer', 'sector': 'creative_language', 'title': 'Graphic Designer', 'tier': 3,
     'core_skills': ['Adobe Creative Suite', 'Layout design', 'Branding', 'Typography', 'Design portfolio'],
     'supporting_skills': ['Figma', 'Print production', 'Motion graphics'],
     'missing_certifications': [],
     'terminology_gap': 'Same title in Canada. Your portfolio matters more than your degree. Note: graphic design is '
                        'not the same as UX design.',
     'recommended_actions': ['Put 6-10 of your best pieces in an online portfolio', 'Add one Canadian-style brand project',
                             'Apply to agencies, in-house teams and freelance'],
     'max_score_without_cert': 100},

    {'id': 'videographer_video_editor', 'sector': 'creative_language', 'title': 'Videographer / Video Editor',
     'tier': 3,
     'core_skills': ['Video editing', 'Camera operation', 'Storytelling', 'Audio editing', 'Video portfolio'],
     'supporting_skills': ['Motion graphics', 'Colour grading', 'Social media video'],
     'missing_certifications': [],
     'terminology_gap': 'Postings say "Videographer", "Video Editor", "Content Creator" or "Multimedia Producer".',
     'recommended_actions': ['Build a 60-90 second showreel', 'Learn Premiere Pro or DaVinci Resolve (free)',
                             'Pitch local businesses and events'],
     'max_score_without_cert': 100},

    {'id': 'photographer', 'sector': 'creative_language', 'title': 'Photographer', 'tier': 3,
     'core_skills': ['Photography', 'Photo editing', 'Lighting', 'Client communication', 'Photo portfolio'],
     'supporting_skills': ['Adobe Lightroom', 'Marketing', 'Booking and invoicing'],
     'missing_certifications': [],
     'terminology_gap': 'Same title in Canada. Most photographers are self-employed; product and corporate work is '
                        'steadier than events alone.',
     'recommended_actions': ['Build an online portfolio by type of work', 'Learn Canadian contract and invoicing basics',
                             'Pitch local businesses for product and team photos'],
     'max_score_without_cert': 100},

    {'id': 'translator_interpreter', 'sector': 'creative_language', 'title': 'Translator / Interpreter', 'tier': 2,
     'core_skills': ['Translation', 'Interpreting', 'Language fluency', 'Proofreading', 'Cultural knowledge'],
     'supporting_skills': ['Translation software', 'Terminology research', 'Confidentiality'],
     'missing_certifications': ['ATIA certification (preferred)'],
     'terminology_gap': 'Yoruba, Igbo, Hausa, Pidgin and French are all used in community interpreting in health, '
                        'courts and settlement. Certification is through ATIA in Alberta.',
     'recommended_actions': ['Look at Association of Translators and Interpreters of Alberta (ATIA) certification',
                             'Take a community interpreting course', 'Register with interpreting agencies and settlement services'],
     'max_score_without_cert': 85},

    {'id': 'technical_writer', 'sector': 'creative_language', 'title': 'Technical Writer', 'tier': 3,
     'core_skills': ['Technical writing', 'Plain language writing', 'Documentation', 'Interviewing experts',
                     'Editing'],
     'supporting_skills': ['Markdown or HTML', 'Screenshots and diagrams', 'Version control'],
     'missing_certifications': [],
     'terminology_gap': 'Engineers, IT staff and teachers who write well move into this. Postings say "Technical '
                        'Writer", "Documentation Specialist" or "Content Designer".',
     'recommended_actions': ['Write 3 sample how-to guides for real software', 'Learn plain-language principles',
                             'Apply to tech, energy and engineering firms'],
     'max_score_without_cert': 100},

    # ── Existing sectors ──
    {'id': 'bookkeeper', 'sector': 'insurance_accounting', 'title': 'Bookkeeper', 'tier': 1,
     'core_skills': ['Bookkeeping', 'Bank reconciliation', 'Accounts payable and receivable', 'QuickBooks or Xero',
                     'GST/HST basics'],
     'supporting_skills': ['Payroll', 'Excel', 'Attention to detail'],
     'missing_certifications': ['Certified Professional Bookkeeper, CPB (preferred)'],
     'terminology_gap': '"Accounts Officer" or "Accounts Clerk" abroad = "Bookkeeper" or "Accounting Clerk" in '
                        'Canada, especially at small businesses.',
     'recommended_actions': ['Learn QuickBooks Online (free certification for users)', 'Learn GST/HST basics',
                             'Look at the CPB Canada certification'],
     'max_score_without_cert': 85},

    {'id': 'insurance_broker', 'sector': 'insurance_accounting', 'title': 'Insurance Broker', 'tier': 2,
     'core_skills': ['Needs assessment', 'Insurance products', 'Quoting', 'Client communication', 'Policy renewals'],
     'supporting_skills': ['CRM software', 'Sales', 'Claims support'],
     'missing_certifications': ['Insurance licence (Alberta Insurance Council)'],
     'terminology_gap': '"Insurance Agent" or "Insurance Marketer" abroad needs a provincial licence in Canada. In '
                        'Alberta that is through the Alberta Insurance Council.',
     'recommended_actions': ['Take the general insurance (Level 1) licensing course and exam',
                             'Join a brokerage that sponsors new licensees', 'Learn the main home and auto products'],
     'max_score_without_cert': 70},

    {'id': 'mortgage_agent', 'sector': 'finance', 'title': 'Mortgage Associate / Mortgage Agent', 'tier': 2,
     'core_skills': ['Financial assessment', 'Mortgage products', 'Loan applications', 'Client communication',
                     'Lender relations'],
     'supporting_skills': ['Credit analysis', 'Sales', 'CRM software'],
     'missing_certifications': ['Mortgage licence (RECA in Alberta)'],
     'terminology_gap': 'Loan or credit officer experience abroad transfers, but brokering mortgages needs a provincial '
                        'licence. In Alberta the title is "Mortgage Associate", licensed by RECA.',
     'recommended_actions': ['Take the RECA mortgage associate licensing course', 'Join a mortgage brokerage for mentoring',
                             'Learn Canadian mortgage basics (stress test, insured mortgages)'],
     'max_score_without_cert': 70},

    {'id': 'recruiter', 'sector': 'human_resources', 'title': 'Recruiter', 'tier': 3,
     'core_skills': ['Candidate sourcing', 'Interviewing', 'Recruitment/ATS systems', 'Job posting',
                     'Stakeholder communication'],
     'supporting_skills': ['LinkedIn Recruiter', 'Employment standards', 'Negotiation'],
     'missing_certifications': [],
     'terminology_gap': '"Recruitment Officer" or "Talent Acquisition Officer" abroad = "Recruiter" or "Talent '
                        'Acquisition Specialist" in Canada.',
     'recommended_actions': ['Learn an ATS from free demos (e.g. Workday, BambooHR)', 'Learn Canadian human rights rules on hiring',
                             'Apply to staffing agencies, a common way in'],
     'max_score_without_cert': 100},

    {'id': 'receptionist', 'sector': 'human_resources', 'title': 'Receptionist', 'tier': 1,
     'core_skills': ['Customer service', 'Phone etiquette', 'Scheduling', 'Data entry', 'Microsoft Office'],
     'supporting_skills': ['Mail handling', 'Confidentiality', 'Multitasking'],
     'missing_certifications': [],
     'terminology_gap': 'Postings say "Receptionist", "Front Desk Administrator" or "Office Assistant".',
     'recommended_actions': ['Brush up Outlook and Excel', 'Show examples of handling busy front desks',
                             'Apply to offices, clinics and dealerships'],
     'max_score_without_cert': 100},

    {'id': 'facilities_manager', 'sector': 'human_resources', 'title': 'Facilities Coordinator / Manager', 'tier': 3,
     'core_skills': ['Maintenance planning', 'Vendor management', 'Health and safety', 'Budgeting',
                     'Building systems'],
     'supporting_skills': ['Space planning', 'Work order systems', 'Contract management'],
     'missing_certifications': ['IFMA Facility Management Professional, FMP (preferred)'],
     'terminology_gap': '"Facility Manager", "Estate Officer" or "Admin Officer (facilities)" abroad = "Facilities '
                        'Coordinator" or "Facilities Manager" in Canada.',
     'recommended_actions': ['Look at the IFMA FMP credential', 'Learn Alberta workplace health and safety basics',
                             'Apply to campuses, hospitals and large offices'],
     'max_score_without_cert': 85},

    {'id': 'architect', 'sector': 'engineering', 'title': 'Architectural Designer / Technologist', 'tier': 2,
     'core_skills': ['Architectural design', 'AutoCAD or Revit', 'Construction drawings', 'Building codes',
                     'Site visits'],
     'supporting_skills': ['Building envelope', 'Wood-frame construction', 'Client communication'],
     'missing_certifications': ['Architect licence, AAA in Alberta via CACB (preferred)'],
     'terminology_gap': 'Architects trained abroad usually start as Architectural Designer or Technologist while '
                        'licensing (often 3-4 years through the CACB and the Alberta Association of Architects). '
                        'Apply for architecture roles, not generic project manager roles.',
     'recommended_actions': ['Submit your documents to the CACB early', 'Learn Revit and the Alberta Building Code',
                             'Apply to small architecture firms as a designer or technologist'],
     'max_score_without_cert': 85},

    {'id': 'urban_planner', 'sector': 'public_sector', 'title': 'Urban Planner', 'tier': 2,
     'core_skills': ['Land use planning', 'Policy research', 'Development review', 'GIS',
                     'Public consultation'],
     'supporting_skills': ['Zoning bylaws', 'Report writing', 'Data analysis'],
     'missing_certifications': ['Registered Professional Planner, RPP (preferred)'],
     'terminology_gap': '"Town Planner" in Nigeria = "Urban Planner" or "Planner" in Canada. The RPP designation is '
                        'through the Alberta Professional Planners Institute (APPI).',
     'recommended_actions': ['Look at APPI membership and the RPP pathway', 'Learn your city\'s land use bylaw',
                             'Apply to municipalities and planning consultancies'],
     'max_score_without_cert': 85},
]


# Licensed paths for internationally trained professionals, and work they can start while they write
# their exams (Banks, 2026-10-22). Bridges are listed per licensed role in core/bridges.py.
QUALIFY_JOBS = [
    {'id': 'physician', 'sector': 'health_community', 'title': 'Physician (internationally trained)', 'tier': 2,
     'core_skills': ['Patient assessment', 'Diagnosis', 'Treatment planning', 'Prescribing',
                     'Clinical documentation'],
     'supporting_skills': ['Patient education', 'Electronic health records', 'Teamwork'],
     'missing_certifications': ['Medical licence (CPSA in Alberta, after MCC exams and residency or a practice-ready assessment)'],
     'terminology_gap': '"Medical Officer", "House Officer" or "Doctor" abroad needs a Canadian licence before you can '
                        'practise. Most internationally trained doctors verify credentials with the Medical Council '
                        'of Canada, pass the MCCQE Part I, then enter residency or a practice-ready assessment. '
                        + ITC_NOTE,
     'recommended_actions': ['Open your physiciansapply.ca account and verify your credentials',
                             'Book the MCCQE Part I', 'Look at the Alberta International Medical Graduate (AIMG) program',
                             'Start a work-while-you-qualify role to build Canadian references'],
     'max_score_without_cert': 70},

    {'id': 'pharmacist', 'sector': 'health_community', 'title': 'Pharmacist (internationally trained)', 'tier': 2,
     'core_skills': ['Medication review', 'Prescription checking', 'Patient counselling', 'Drug interactions',
                     'Pharmacy law'],
     'supporting_skills': ['Pharmacy software', 'Compounding', 'Inventory management'],
     'missing_certifications': ['Pharmacist licence (Alberta College of Pharmacy, after PEBC exams)'],
     'terminology_gap': 'Pharmacists trained abroad pass the PEBC evaluation and qualifying exams and complete practical '
                        'training before registering. ' + ITC_NOTE,
     'recommended_actions': ['Apply to the Pharmacy Examining Board of Canada (PEBC) for document evaluation',
                             'Prepare for the PEBC Evaluating Exam', 'Start as a pharmacy assistant to learn Canadian practice'],
     'max_score_without_cert': 70},

    {'id': 'pharmacy_assistant', 'sector': 'health_community', 'title': 'Pharmacy Assistant', 'tier': 1,
     'core_skills': ['Prescription intake', 'Customer service', 'Inventory management', 'Pharmacy software',
                     'Attention to detail'],
     'supporting_skills': ['Insurance billing', 'Medical terminology', 'Cash handling'],
     'missing_certifications': [],
     'terminology_gap': 'Pharmacy assistants are not a licensed role in Alberta, so pharmacists and pharmacy '
                        'technicians trained abroad can start here while they write their exams.',
     'recommended_actions': ['Learn the drug names you\'ll see most (brand and generic)',
                             'Apply to community pharmacies and grocery-store pharmacies',
                             'Tell the pharmacist you\'re writing PEBC exams: many will mentor you'],
     'max_score_without_cert': 100},

    {'id': 'clinical_research_coordinator', 'sector': 'health_community', 'title': 'Clinical Research Coordinator',
     'tier': 3,
     'core_skills': ['Good Clinical Practice', 'Informed consent', 'Study coordination', 'Data collection',
                     'Research ethics'],
     'supporting_skills': ['Medical terminology', 'Regulatory documents', 'Patient communication'],
     'missing_certifications': ['GCP training certificate (preferred)'],
     'terminology_gap': 'Doctors, pharmacists, nurses and scientists trained abroad often start here while they write '
                        'licensing exams. Postings say "Clinical Research Coordinator", "Research Assistant (Clinical)" '
                        'or "Clinical Trials Assistant".',
     'recommended_actions': ['Complete a free online Good Clinical Practice (GCP) course',
                             'Apply to university hospitals and research institutes',
                             'Highlight any trials or research you did abroad'],
     'max_score_without_cert': 85},

    {'id': 'drug_safety_associate', 'sector': 'health_community',
     'title': 'Drug Safety / Pharmacovigilance Associate', 'tier': 3,
     'core_skills': ['Adverse event reporting', 'Medical terminology', 'Case processing', 'Regulatory reporting',
                     'Attention to detail'],
     'supporting_skills': ['MedDRA coding', 'Medical writing', 'Safety databases'],
     'missing_certifications': [],
     'terminology_gap': 'Pharmacists, doctors and nurses trained abroad move into this without a Canadian licence. '
                        'Postings say "Drug Safety Associate", "Pharmacovigilance Specialist" or "Case Processor", '
                        'often at pharmaceutical companies and research organisations, sometimes remote.',
     'recommended_actions': ['Take a short pharmacovigilance course', 'Learn MedDRA coding basics',
                             'Apply to pharmaceutical companies and contract research organisations'],
     'max_score_without_cert': 100},

    {'id': 'medical_lab_assistant', 'sector': 'health_community', 'title': 'Medical Laboratory Assistant', 'tier': 1,
     'core_skills': ['Specimen collection', 'Phlebotomy', 'Specimen processing', 'Laboratory safety',
                     'Data entry'],
     'supporting_skills': ['Patient communication', 'Medical terminology', 'Quality control'],
     'missing_certifications': ['Medical laboratory assistant certificate (preferred)'],
     'terminology_gap': 'Medical laboratory scientists trained abroad often work as Medical Laboratory Assistants or '
                        'Phlebotomists while completing CSMLS certification.',
     'recommended_actions': ['Take a phlebotomy course', 'Look at the CSMLS laboratory assistant certification',
                             'Apply to community labs and hospitals'],
     'max_score_without_cert': 85},

    {'id': 'rehab_assistant', 'sector': 'health_community', 'title': 'Rehabilitation / Physiotherapy Assistant',
     'tier': 1,
     'core_skills': ['Therapeutic exercise', 'Mobility assistance', 'Patient care', 'Clinical documentation',
                     'Equipment setup'],
     'supporting_skills': ['Patient education', 'First aid and CPR', 'Teamwork'],
     'missing_certifications': [],
     'terminology_gap': 'Physiotherapists trained abroad often start as Physiotherapy Assistants or Rehabilitation '
                        'Assistants under a registered physiotherapist while completing their CAPR assessment.',
     'recommended_actions': ['Get first aid and CPR certification', 'Apply to physiotherapy clinics and hospitals',
                             'Ask about tuition support for your licensing exams'],
     'max_score_without_cert': 100},

    {'id': 'veterinary_assistant', 'sector': 'science_agriculture', 'title': 'Veterinary Assistant', 'tier': 1,
     'core_skills': ['Animal handling', 'Animal care', 'Cleaning and sterilisation', 'Client service',
                     'Record keeping'],
     'supporting_skills': ['Reception duties', 'Inventory management', 'Teamwork'],
     'missing_certifications': [],
     'terminology_gap': 'Veterinarians and veterinary technologists trained abroad often start as Veterinary Assistants '
                        'while they complete licensing.',
     'recommended_actions': ['Apply to clinics, shelters and boarding facilities',
                             'Tell the clinic you\'re qualifying as a vet or technologist', 'Learn the clinic software from demos'],
     'max_score_without_cert': 100},
]

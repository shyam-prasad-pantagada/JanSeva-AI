-- CivicNavigator AI — Seed Data
-- Verified data for 3 issue types: Passport, Corruption Complaint, Property Tax (Karnataka)

-- Authority Levels
INSERT INTO authority_levels (name) VALUES ('Central');
INSERT INTO authority_levels (name) VALUES ('State');
INSERT INTO authority_levels (name) VALUES ('Local');

-- States (subset relevant to seed data + major states)
INSERT INTO states (name, code, is_union_territory) VALUES ('Andhra Pradesh', 'AP', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Karnataka', 'KA', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Tamil Nadu', 'TN', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Maharashtra', 'MH', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Telangana', 'TS', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Uttar Pradesh', 'UP', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Delhi', 'DL', 1);
INSERT INTO states (name, code, is_union_territory) VALUES ('Kerala', 'KL', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Gujarat', 'GJ', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Rajasthan', 'RJ', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('West Bengal', 'WB', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Madhya Pradesh', 'MP', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Bihar', 'BH', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Punjab', 'PB', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Haryana', 'HR', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Odisha', 'OD', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Assam', 'AS', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Jharkhand', 'JH', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Chhattisgarh', 'CG', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Uttarakhand', 'UK', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Goa', 'GA', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Himachal Pradesh', 'HP', 0);
INSERT INTO states (name, code, is_union_territory) VALUES ('Jammu and Kashmir', 'JK', 1);
INSERT INTO states (name, code, is_union_territory) VALUES ('Chandigarh', 'CH', 1);

-- ===== DEPARTMENTS =====

-- Central: Ministry of External Affairs — Passport Seva
INSERT INTO departments (name, authority_level_id, state_id, parent_ministry, description)
VALUES (
    'Passport Seva Division',
    1, NULL,
    'Ministry of External Affairs',
    'Handles issuance and renewal of Indian passports through Passport Seva Kendras across India.'
);

-- Central: Department of Administrative Reforms & Public Grievances (DARPG)
INSERT INTO departments (name, authority_level_id, state_id, parent_ministry, description)
VALUES (
    'Department of Administrative Reforms and Public Grievances (DARPG)',
    1, NULL,
    'Ministry of Personnel, Public Grievances and Pensions',
    'Operates the Centralized Public Grievance Redress and Monitoring System (CPGRAMS) for grievances against central government offices.'
);

-- Central: Central Vigilance Commission (CVC)
INSERT INTO departments (name, authority_level_id, state_id, parent_ministry, description)
VALUES (
    'Central Vigilance Commission (CVC)',
    1, NULL,
    NULL,
    'Apex anti-corruption body for the central government. Handles vigilance complaints against central government employees.'
);

-- State (Karnataka): BBMP Revenue — Property Tax
INSERT INTO departments (name, authority_level_id, state_id, parent_ministry, description)
VALUES (
    'Bruhat Bengaluru Mahanagara Palike (BBMP) — Revenue Section',
    3, 2,  -- Local authority, Karnataka (id=2)
    'Urban Development Department, Govt. of Karnataka',
    'Handles property tax assessment, collection, and related services for Bangalore city.'
);

-- State (Karnataka): Atal Jana Snehi Kendra
INSERT INTO departments (name, authority_level_id, state_id, parent_ministry, description)
VALUES (
    'Karnataka State Government — e-Governance',
    2, 2,
    'Department of Personnel and Administrative Reforms, Govt. of Karnataka',
    'Provides citizen services through Atal Jana Snehi Kendras and the Karnataka One portal.'
);

-- ===== PORTALS =====

-- Passport Seva Portal
INSERT INTO portals (name, department_id, official_url, url_verified_date, portal_type, requires_login)
VALUES (
    'Passport Seva Online Portal',
    1,
    'https://www.passportindia.gov.in',
    '2026-07-15',
    'service',
    1
);

-- CPGRAMS
INSERT INTO portals (name, department_id, official_url, url_verified_date, portal_type, requires_login)
VALUES (
    'CPGRAMS (Centralized Public Grievance Redress and Monitoring System)',
    2,
    'https://pgportal.gov.in',
    '2026-07-15',
    'grievance',
    1
);

-- CVC Complaint Portal
INSERT INTO portals (name, department_id, official_url, url_verified_date, portal_type, requires_login)
VALUES (
    'CVC Online Complaint',
    3,
    'https://cvc.gov.in',
    '2026-07-15',
    'grievance',
    0
);

-- BBMP Property Tax Portal
INSERT INTO portals (name, department_id, official_url, url_verified_date, portal_type, requires_login)
VALUES (
    'BBMP Property Tax (SAS Application)',
    4,
    'https://bbmptax.karnataka.gov.in',
    '2026-07-15',
    'service',
    1
);

-- Karnataka One Portal
INSERT INTO portals (name, department_id, official_url, url_verified_date, portal_type, requires_login)
VALUES (
    'Karnataka One (Atal Jana Snehi Kendra)',
    5,
    'https://karnataka.gov.in/karnatakaone',
    '2026-07-15',
    'service',
    0
);

-- ===== ISSUE TYPES =====

-- 1. Passport Application (New)
INSERT INTO issue_types (name, slug, domain, category, default_department_id, default_portal_id, jurisdiction_note)
VALUES (
    'Passport Application (New / Renewal)',
    'passport_application',
    'service',
    'identity_document',
    1, 1,
    'Central jurisdiction — same process nationwide via Passport Seva Kendras.'
);

-- 2. Corruption / Bribery Complaint (Central Government)
INSERT INTO issue_types (name, slug, domain, category, default_department_id, default_portal_id, jurisdiction_note)
VALUES (
    'Corruption or Bribery Complaint (Central Government)',
    'corruption_complaint_central',
    'complaint',
    'corruption',
    2, 2,
    'For complaints against central government employees. For state-level corruption, contact the respective State Anti-Corruption Bureau (ACB) or Lokayukta.'
);

-- 3. Property Tax Payment (Bangalore / BBMP)
INSERT INTO issue_types (name, slug, domain, category, default_department_id, default_portal_id, jurisdiction_note)
VALUES (
    'Property Tax Payment',
    'property_tax_payment',
    'service',
    'municipal_services',
    4, 4,
    'Property tax is a municipal/local body function. The portal and process varies by city. Default shown is for Bangalore (BBMP).'
);

-- ===== FULFILLMENT MODES =====

-- Passport: Hybrid (online form + in-person at PSK)
INSERT INTO fulfillment_modes (issue_type_id, state_id, mode, offline_center_type)
VALUES (1, NULL, 'hybrid', 'Passport Seva Kendra (PSK) / Post Office Passport Seva Kendra (POPSK)');

-- Corruption Complaint: Online
INSERT INTO fulfillment_modes (issue_type_id, state_id, mode, offline_center_type)
VALUES (2, NULL, 'online', NULL);

-- Property Tax (Karnataka/Bangalore): Hybrid
INSERT INTO fulfillment_modes (issue_type_id, state_id, mode, offline_center_type)
VALUES (3, 2, 'hybrid', 'BBMP Zonal Office / Atal Jana Snehi Kendra');

-- ===== PROCEDURE STEPS =====

-- Passport Application Steps
INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 1,
    'Visit the Passport Seva portal and register a new account using your email ID. If you already have an account, log in.',
    '[]',
    '5-10 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 2,
    'Click "Apply for Fresh Passport / Re-issue of Passport" and fill out the online application form. Choose between Normal or Tatkaal (urgent) processing.',
    '["Aadhaar Card", "Proof of Address (Utility bill / Bank statement / Voter ID)", "Proof of Date of Birth (Birth certificate / School leaving certificate / Aadhaar)"]',
    '20-30 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 3,
    'Pay the application fee online (₹1,500 for normal 36-page booklet; ₹3,500 for Tatkaal). Keep the payment receipt.',
    '[]',
    '5 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 4,
    'Schedule an appointment at your nearest Passport Seva Kendra (PSK) or Post Office Passport Seva Kendra (POPSK).',
    '[]',
    '5 minutes (appointment availability varies)',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 5,
    'Visit the PSK/POPSK on your appointment date with original documents and photocopies. You will go through document verification, biometrics, and photo capture at the centre.',
    '["Original Aadhaar Card", "Original proof of address", "Original proof of date of birth", "Printed application receipt", "Payment receipt", "2 passport-size photographs (if required)"]',
    '2-4 hours at the centre',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    1, 6,
    'After the PSK visit, police verification will be initiated (for fresh passports). Track your application status on the Passport Seva portal using your Application Reference Number (ARN).',
    '[]',
    'Normal: 15-30 working days; Tatkaal: 1-3 working days (after PSK visit)',
    '2026-07-15'
);

-- Corruption Complaint Steps
INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    2, 1,
    'Visit the CPGRAMS portal (pgportal.gov.in). You can file a grievance without registration, but registering allows you to track your complaint status later.',
    '[]',
    '5 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    2, 2,
    'Click "Lodge a Grievance" and select the appropriate ministry/department against which you have a complaint. For vigilance/bribery matters specifically, you may also file directly with the CVC at cvc.gov.in.',
    '["Description of the incident with dates and names", "Any supporting evidence (receipts, screenshots, recordings if legally obtained)", "Your contact details for follow-up"]',
    '15-20 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    2, 3,
    'Fill out the grievance form with full details: describe the incident clearly, mention the official(s) involved (if known), the date and location, and what you expect as resolution.',
    '[]',
    '10-15 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    2, 4,
    'Submit the grievance. You will receive a unique Registration Number. Save this — you will need it to track the status of your complaint on the portal.',
    '[]',
    'Immediate (upon submission)',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    2, 5,
    'Track your grievance status by logging into CPGRAMS with your Registration Number. The department must respond within 60 days. If unsatisfied with the response, you can file an appeal on the same portal.',
    '[]',
    'Response expected within 60 days',
    '2026-07-15'
);

-- Property Tax (BBMP Bangalore) Steps
INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    3, 1,
    'Visit the BBMP Property Tax portal (bbmptax.karnataka.gov.in). You can search for your property using your SAS Application Number, PID, or Owner Name.',
    '["Property Identification Number (PID) or SAS Application Number"]',
    '5 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    3, 2,
    'Review the property tax assessment details displayed. Verify the property dimensions, zone, and usage type are correct. If there are discrepancies, note them for correction at the BBMP zonal office.',
    '["Khata certificate / extract", "Previous tax payment receipts"]',
    '5-10 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    3, 3,
    'Click "Pay Tax" and complete the payment online via net banking, debit card, or credit card. Download and save the payment receipt.',
    '[]',
    '5-10 minutes',
    '2026-07-15'
);

INSERT INTO procedure_steps (issue_type_id, step_number, instruction, required_documents, estimated_time, last_verified_date)
VALUES (
    3, 4,
    'If you prefer offline payment or need to correct assessment details, visit your nearest BBMP Zonal Office or Atal Jana Snehi Kendra with your property documents.',
    '["Khata certificate", "Previous tax receipts", "Property sale deed (if new property)", "Aadhaar Card"]',
    '1-2 hours (at the office)',
    '2026-07-15'
);

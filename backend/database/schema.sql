-- CivicNavigator AI — Database Schema (SQLite-compatible)
-- Adapted from the blueprint's PostgreSQL schema

-- Authority levels: Central, State, Local/Municipal
CREATE TABLE IF NOT EXISTS authority_levels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE  -- 'Central', 'State', 'Local'
);

-- States/UTs of India
CREATE TABLE IF NOT EXISTS states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10) NOT NULL UNIQUE,  -- e.g. 'AP', 'TS', 'KA'
    is_union_territory BOOLEAN DEFAULT 0
);

-- Departments (both central and state-level)
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    authority_level_id INTEGER REFERENCES authority_levels(id),
    state_id INTEGER REFERENCES states(id),  -- NULL for central departments
    parent_ministry VARCHAR(200),
    description TEXT
);

-- Official portals (CPGRAMS, Passport Seva, state portals, etc.)
CREATE TABLE IF NOT EXISTS portals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    department_id INTEGER REFERENCES departments(id),
    official_url VARCHAR(500) NOT NULL,
    url_verified_date DATE NOT NULL,  -- last human verification
    portal_type VARCHAR(50),  -- 'grievance', 'service', 'both'
    requires_login BOOLEAN DEFAULT 1
);

-- Service/complaint types, mapped to departments and portals
CREATE TABLE IF NOT EXISTS issue_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,  -- machine-friendly identifier
    domain VARCHAR(20) NOT NULL,          -- 'complaint' or 'service'
    category VARCHAR(100),                -- e.g. 'corruption', 'infrastructure', 'identity_document'
    default_department_id INTEGER REFERENCES departments(id),
    default_portal_id INTEGER REFERENCES portals(id),
    jurisdiction_note TEXT
);

-- Handles state-specific overrides where jurisdiction differs from the default
CREATE TABLE IF NOT EXISTS state_overrides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_type_id INTEGER REFERENCES issue_types(id),
    state_id INTEGER REFERENCES states(id),
    department_id INTEGER REFERENCES departments(id),
    portal_id INTEGER REFERENCES portals(id)
);

-- Fulfillment mode + offline center info
CREATE TABLE IF NOT EXISTS fulfillment_modes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_type_id INTEGER REFERENCES issue_types(id),
    state_id INTEGER REFERENCES states(id),  -- NULL = applies nationally
    mode VARCHAR(20) NOT NULL,   -- 'online', 'offline', 'hybrid'
    offline_center_type VARCHAR(100)
);

-- Step-by-step procedural guide
CREATE TABLE IF NOT EXISTS procedure_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_type_id INTEGER REFERENCES issue_types(id),
    step_number INTEGER NOT NULL,
    instruction TEXT NOT NULL,
    required_documents TEXT,  -- JSON array string
    estimated_time VARCHAR(100),
    last_verified_date DATE NOT NULL
);

-- Query log for continuous improvement (anonymized)
CREATE TABLE IF NOT EXISTS query_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_query TEXT,
    extracted_issue_type_slug VARCHAR(100),
    classifier_confidence REAL,
    was_manual_mode BOOLEAN,
    resolved BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

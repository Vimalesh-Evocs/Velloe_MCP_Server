CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150),
    tagline TEXT,
    about TEXT,
    mission TEXT,
    vision TEXT,
    headquarters VARCHAR(200),
    website VARCHAR(255),
    linkedin VARCHAR(255),
    youtube VARCHAR(255),
    email VARCHAR(150)
);

CREATE TABLE leadership (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150),
    designation VARCHAR(150),
    department VARCHAR(150),
    biography TEXT,
    linkedin_url VARCHAR(255)
);

CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    service_name VARCHAR(200),
    short_description TEXT,
    detailed_description TEXT,
    business_value TEXT,
    status VARCHAR(50)
);

CREATE TABLE capabilities (
    id SERIAL PRIMARY KEY,
    service_id INT REFERENCES services(id),
    capability_name VARCHAR(200),
    description TEXT
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    product_name VARCHAR(200),
    category VARCHAR(150),
    description TEXT,
    business_problem TEXT,
    target_users TEXT,
    status VARCHAR(50)
);

CREATE TABLE product_features (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id),
    feature_name VARCHAR(200),
    feature_description TEXT
);

CREATE TABLE case_studies (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255),
    industry VARCHAR(150),
    customer_type VARCHAR(150),
    challenge TEXT,
    solution TEXT,
    implementation TEXT,
    outcome TEXT
);

CREATE TABLE case_study_results (
    id SERIAL PRIMARY KEY,
    case_study_id INT REFERENCES case_studies(id),
    metric_name VARCHAR(150),
    metric_value VARCHAR(150)
);

CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    country VARCHAR(100),
    city VARCHAR(100),
    office_type VARCHAR(100),
    address VARCHAR(255)
);

CREATE TABLE contacts (
    id SERIAL PRIMARY KEY,
    contact_type VARCHAR(100),
    email VARCHAR(150),
    phone VARCHAR(50),
    website VARCHAR(255),
    linkedin VARCHAR(255),
    youtube VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE operational_principles (
    id SERIAL PRIMARY KEY,
    principle_title VARCHAR(200),
    description TEXT
);

CREATE TABLE performance_metrics (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(150),
    metric_value VARCHAR(150),
    description TEXT
);

CREATE TABLE knowledge_pages (
    id SERIAL PRIMARY KEY,
    page_title VARCHAR(255),
    slug VARCHAR(255),
    page_category VARCHAR(100),
    content TEXT,
    source VARCHAR(255)
);

CREATE TABLE faqs (
    id SERIAL PRIMARY KEY,
    question TEXT,
    answer TEXT,
    category VARCHAR(100)
);

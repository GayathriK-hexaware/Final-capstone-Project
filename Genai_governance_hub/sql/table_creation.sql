IF DB_ID('genai_governance_db') IS NULL
BEGIN
    CREATE DATABASE genai_governance_db;
END;
GO

USE genai_governance_db;
GO

CREATE TABLE departments (
    department_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE users (
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    department_id INT NOT NULL,
    name NVARCHAR(100) NOT NULL,
    email NVARCHAR(150) NOT NULL UNIQUE,
    role NVARCHAR(40) NOT NULL
        CHECK (role IN ('Employee', 'PromptAuthor', 'Reviewer', 'Admin')),
    CONSTRAINT fk_users_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE ai_models (
    model_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE,
    price_per_1k_tokens DECIMAL(10,4) NOT NULL CHECK (price_per_1k_tokens >= 0),
    is_approved BIT NOT NULL DEFAULT 0
);

CREATE TABLE prompt_templates (
    prompt_id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(150) NOT NULL UNIQUE,
    body NVARCHAR(MAX) NOT NULL,
    status NVARCHAR(20) NOT NULL DEFAULT 'Draft'
        CHECK (status IN ('Draft', 'InReview', 'Approved', 'Retired')),
    author_id INT NOT NULL,
    CONSTRAINT fk_prompts_author FOREIGN KEY (author_id) REFERENCES users(user_id)
);

CREATE TABLE tags (
    tag_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE prompt_tags (
    prompt_id INT NOT NULL,
    tag_id INT NOT NULL,
    PRIMARY KEY (prompt_id, tag_id),
    CONSTRAINT fk_pt_prompt FOREIGN KEY (prompt_id) REFERENCES prompt_templates(prompt_id),
    CONSTRAINT fk_pt_tag FOREIGN KEY (tag_id) REFERENCES tags(tag_id)
);

CREATE TABLE department_budgets (
    budget_id INT IDENTITY(1,1) PRIMARY KEY,
    department_id INT NOT NULL,
    budget_month CHAR(7) NOT NULL,
    limit_amount DECIMAL(12,2) NOT NULL CHECK (limit_amount > 0),
    spent_amount DECIMAL(12,2) NOT NULL DEFAULT 0 CHECK (spent_amount >= 0),
    CONSTRAINT uq_dept_month UNIQUE (department_id, budget_month),
    CONSTRAINT fk_budgets_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE usage_events (
    event_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    department_id INT NOT NULL,
    model_id INT NOT NULL,
    prompt_id INT NOT NULL,
    tokens_used INT NOT NULL CHECK (tokens_used > 0),
    cost_amount DECIMAL(12,4) NOT NULL CHECK (cost_amount >= 0),
    event_time DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT fk_usage_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_usage_dept FOREIGN KEY (department_id) REFERENCES departments(department_id),
    CONSTRAINT fk_usage_model FOREIGN KEY (model_id) REFERENCES ai_models(model_id),
    CONSTRAINT fk_usage_prompt FOREIGN KEY (prompt_id) REFERENCES prompt_templates(prompt_id)
);

CREATE TABLE violations (
    violation_id INT IDENTITY(1,1) PRIMARY KEY,
    event_id INT NULL,
    department_id INT NOT NULL,
    violation_type NVARCHAR(50) NOT NULL,
    status NVARCHAR(20) NOT NULL DEFAULT 'Open'
        CHECK (status IN ('Open', 'Resolved')),
    resolution_note NVARCHAR(500) NULL,
    created_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT fk_viol_event FOREIGN KEY (event_id) REFERENCES usage_events(event_id),
    CONSTRAINT fk_viol_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

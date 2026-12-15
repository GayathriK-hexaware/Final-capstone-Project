INSERT INTO departments (name) VALUES
('Engineering'), ('Finance'), ('HR'), ('Marketing'), ('Operations');


INSERT INTO users (department_id, name, email, role) VALUES
(1, 'Arun', 'arun@corp.local', 'PromptAuthor'),
(1, 'Divya', 'divya@corp.local', 'Employee'),
(2, 'Karthik', 'karthik@corp.local', 'Reviewer'),
(3, 'Meena', 'meena@corp.local', 'Employee'),
(4, 'Suresh', 'suresh@corp.local', 'Admin');

INSERT INTO ai_models (name, price_per_1k_tokens, is_approved) VALUES
('gpt-4o-mini', 0.0015, 1),
('gpt-4o', 0.0050, 1),
('claude-sonnet', 0.0030, 1),
('gemini-flash', 0.0010, 1),
('shadow-llm-beta', 0.0100, 0);

INSERT INTO prompt_templates (title, body, status, author_id) VALUES
('PR Code Review', 'Review diff for bugs and edge cases.', 'Approved', 1),
('SQL Query Explainer', 'Explain joins and indexes simply.', 'Approved', 1),
('Policy Q&A', 'Answer using HR handbook only.', 'Approved', 1),
('Ad Copy Draft', 'Write 3 short product taglines.', 'Draft', 1),
('Legacy Summary', 'Old summary template.', 'Retired', 1);

INSERT INTO tags (name) VALUES
('engineering'), ('sql'), ('hr'), ('marketing'), ('compliance');

INSERT INTO prompt_tags (prompt_id, tag_id) VALUES
(1, 1), (2, 1), (2, 2), (3, 3), (3, 5), (4, 4);

INSERT INTO department_budgets (department_id, budget_month, limit_amount, spent_amount) VALUES
(1, '2026-12', 100.00, 18.00),
(2, '2026-12', 50.00, 42.00),
(3, '2026-12', 40.00, 5.00),
(4, '2026-12', 60.00, 10.00),
(5, '2026-12', 80.00, 12.00);

INSERT INTO usage_events (user_id, department_id, model_id, prompt_id, tokens_used, cost_amount, event_time) VALUES
(1, 1, 1, 1, 4000, 0.0060, '2026-12-01T10:00:00'),
(2, 1, 2, 1, 2000, 0.0100, '2026-12-01T11:30:00'),
(1, 1, 3, 2, 3000, 0.0090, '2026-12-02T09:15:00'),
(2, 1, 1, 2, 5000, 0.0075, '2026-12-02T14:00:00'),
(3, 2, 2, 2, 4000, 0.0200, '2026-12-03T10:20:00'),
(3, 2, 3, 1, 2000, 0.0060, '2026-12-03T16:00:00'),
(4, 3, 4, 3, 6000, 0.0060, '2026-12-04T11:00:00'),
(4, 3, 1, 3, 4000, 0.0060, '2026-12-04T15:10:00'),
(5, 4, 1, 1, 2000, 0.0030, '2026-12-05T10:00:00'),
(2, 1, 2, 1, 6000, 0.0300, '2026-12-06T12:00:00'),
(1, 1, 3, 2, 5000, 0.0150, '2026-12-07T09:45:00'),
(3, 2, 2, 2, 3000, 0.0150, '2026-12-08T13:30:00'),
(4, 3, 4, 3, 5000, 0.0050, '2026-12-09T10:05:00'),
(2, 5, 1, 1, 8000, 0.0120, '2026-12-10T17:00:00'),
(1, 1, 4, 2, 7000, 0.0070, '2026-12-11T09:00:00');

INSERT INTO violations (event_id, department_id, violation_type, status, resolution_note) VALUES
(NULL, 1, 'UnapprovedModel', 'Open', NULL),
(NULL, 4, 'UnapprovedPrompt', 'Open', NULL),
(NULL, 2, 'BudgetExceeded', 'Resolved', 'Temporary cap reviewed by Finance'),
(NULL, 1, 'UnapprovedModel', 'Resolved', 'Switched team to gpt-4o-mini'),
(NULL, 3, 'UnapprovedPrompt', 'Open', NULL);

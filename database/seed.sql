-- ============================================================================
-- Futuryn AI - Realistic Seed Data for Mid-Term Demo
-- 8 Careers, 32 Skills, 4 Assessment Questions (+ Skills Step), 40 Roadmap Steps
-- All rule-based weights live in MySQL (no hardcoded percentages in Python).
-- ============================================================================

SET NAMES utf8mb4;

-- 1. Careers (8)
INSERT INTO careers (title, slug, category, description, job_outlook, avg_salary_range) VALUES
('Web Developer', 'web-developer', 'Software & Web',
 'A web developer designs, builds, and maintains responsive websites and web applications using front-end and back-end technologies to deliver fast, accessible user experiences.',
 'Strong global demand across startups, agencies, and enterprises; freelance and remote opportunities remain abundant.',
 'PKR 80k - 250k / mo (Entry-Mid)'),

('Data Analyst', 'data-analyst', 'Data & Analytics',
 'A data analyst collects, cleans, analyzes, and visualizes structured datasets to uncover trends, answer business questions, and guide data-driven decisions.',
 'Rapidly growing demand across fintech, telecom, healthcare, e-commerce, and government analytics teams.',
 'PKR 90k - 260k / mo (Entry-Mid)'),

('UI/UX Designer', 'ui-ux-designer', 'Design & Product',
 'A UI/UX designer researches user behavior, designs wireframes and interactive prototypes, and crafts clean, intuitive visual interfaces for web and mobile products.',
 'Steady demand as digital products compete on usability, accessibility, and cohesive design systems.',
 'PKR 75k - 240k / mo (Entry-Mid)'),

('Mobile App Developer', 'mobile-app-developer', 'Software & Web',
 'A mobile app developer builds native and cross-platform applications for Android and iOS, optimizing performance, offline storage, APIs, and mobile user experience.',
 'High demand driven by mobile-first services, fintech apps, e-commerce, and on-demand platforms.',
 'PKR 95k - 280k / mo (Entry-Mid)'),

('Cyber Security Analyst', 'cyber-security-analyst', 'Security & Networking',
 'A cyber security analyst monitors networks and systems, investigates threats, performs vulnerability assessments, and implements safeguards to protect digital assets.',
 'Critically high demand globally due to rising cyber threats, cloud adoption, and compliance standards.',
 'PKR 110k - 320k / mo (Entry-Mid)'),

('AI / Machine Learning Engineer', 'ai-ml-engineer', 'Artificial Intelligence',
 'An AI/ML engineer prepares datasets, trains and evaluates predictive models, and integrates machine learning or LLM capabilities into production software systems.',
 'One of the fastest-growing computing roles worldwide across research labs, SaaS, and automation sectors.',
 'PKR 120k - 350k / mo (Entry-Mid)'),

('Backend Software Engineer', 'backend-software-engineer', 'Software & Web',
 'A backend engineer architects server-side business logic, REST APIs, authentication, databases, and scalable services that power modern digital platforms.',
 'Consistently high demand across enterprise software, banking, cloud SaaS, and high-traffic platforms.',
 'PKR 100k - 300k / mo (Entry-Mid)'),

('Cloud / DevOps Engineer', 'cloud-devops-engineer', 'Cloud & Infrastructure',
 'A cloud/DevOps engineer automates deployments, manages CI/CD pipelines, monitors infrastructure health, and ensures applications run reliably and securely in the cloud.',
 'Strong and expanding demand as organizations modernize infrastructure with containers and cloud platforms.',
 'PKR 115k - 330k / mo (Entry-Mid)');

-- 2. Skills (32)
INSERT INTO skills (name, category) VALUES
('HTML5', 'Web'),
('CSS3 & Bootstrap', 'Web'),
('JavaScript', 'Programming'),
('React.js', 'Web'),
('Python', 'Programming'),
('SQL & Databases', 'Data'),
('Flask / Django', 'Backend'),
('REST APIs', 'Backend'),
('Git & GitHub', 'Tools'),
('Problem Solving', 'Core'),
('Communication', 'Soft Skill'),
('Statistics & Probability', 'Data'),
('Excel & Spreadsheets', 'Data'),
('Data Visualization (Power BI / Tableau)', 'Data'),
('Pandas & NumPy', 'Data'),
('Figma & Prototyping', 'Design'),
('Wireframing & User Flows', 'Design'),
('User Research & Testing', 'Design'),
('Visual Design & Typography', 'Design'),
('Flutter / Dart', 'Mobile'),
('Java / Kotlin', 'Mobile'),
('Networking Fundamentals', 'Security'),
('Linux Administration', 'Systems'),
('Ethical Hacking & OWASP', 'Security'),
('Risk & Threat Analysis', 'Security'),
('Machine Learning (Scikit-learn)', 'AI/ML'),
('Deep Learning & PyTorch', 'AI/ML'),
('Data Structures & Algorithms', 'Core'),
('System Design Basics', 'Backend'),
('Docker & Containers', 'Cloud'),
('CI/CD & Automation', 'Cloud'),
('Cloud Platforms (AWS / Azure)', 'Cloud');

-- 3. Career-to-Skill Requirements (career_id, skill_id, weight, is_core)
-- Web Developer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'HTML5' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'CSS3 & Bootstrap', 1.00, 1 UNION ALL
    SELECT 'JavaScript', 1.00, 1 UNION ALL
    SELECT 'React.js', 0.85, 1 UNION ALL
    SELECT 'REST APIs', 0.80, 1 UNION ALL
    SELECT 'SQL & Databases', 0.70, 0 UNION ALL
    SELECT 'Git & GitHub', 0.75, 1 UNION ALL
    SELECT 'Problem Solving', 0.70, 0
) x
JOIN careers c ON c.slug = 'web-developer'
JOIN skills s ON s.name = x.sname;

-- Data Analyst
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'SQL & Databases' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Excel & Spreadsheets', 0.90, 1 UNION ALL
    SELECT 'Statistics & Probability', 0.95, 1 UNION ALL
    SELECT 'Data Visualization (Power BI / Tableau)', 1.00, 1 UNION ALL
    SELECT 'Python', 0.80, 1 UNION ALL
    SELECT 'Pandas & NumPy', 0.85, 1 UNION ALL
    SELECT 'Communication', 0.75, 0 UNION ALL
    SELECT 'Problem Solving', 0.70, 0
) x
JOIN careers c ON c.slug = 'data-analyst'
JOIN skills s ON s.name = x.sname;

-- UI/UX Designer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Figma & Prototyping' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Wireframing & User Flows', 1.00, 1 UNION ALL
    SELECT 'User Research & Testing', 0.95, 1 UNION ALL
    SELECT 'Visual Design & Typography', 0.95, 1 UNION ALL
    SELECT 'Communication', 0.85, 1 UNION ALL
    SELECT 'HTML5', 0.55, 0 UNION ALL
    SELECT 'CSS3 & Bootstrap', 0.60, 0
) x
JOIN careers c ON c.slug = 'ui-ux-designer'
JOIN skills s ON s.name = x.sname;

-- Mobile App Developer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Flutter / Dart' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Java / Kotlin', 0.90, 1 UNION ALL
    SELECT 'REST APIs', 0.85, 1 UNION ALL
    SELECT 'Git & GitHub', 0.80, 1 UNION ALL
    SELECT 'SQL & Databases', 0.65, 0 UNION ALL
    SELECT 'Data Structures & Algorithms', 0.75, 0 UNION ALL
    SELECT 'Problem Solving', 0.75, 0
) x
JOIN careers c ON c.slug = 'mobile-app-developer'
JOIN skills s ON s.name = x.sname;

-- Cyber Security Analyst
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Networking Fundamentals' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Linux Administration', 0.95, 1 UNION ALL
    SELECT 'Ethical Hacking & OWASP', 1.00, 1 UNION ALL
    SELECT 'Risk & Threat Analysis', 0.90, 1 UNION ALL
    SELECT 'Python', 0.75, 0 UNION ALL
    SELECT 'Problem Solving', 0.80, 1 UNION ALL
    SELECT 'Communication', 0.65, 0
) x
JOIN careers c ON c.slug = 'cyber-security-analyst'
JOIN skills s ON s.name = x.sname;

-- AI / Machine Learning Engineer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Python' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Statistics & Probability', 0.95, 1 UNION ALL
    SELECT 'Pandas & NumPy', 0.90, 1 UNION ALL
    SELECT 'Machine Learning (Scikit-learn)', 1.00, 1 UNION ALL
    SELECT 'Deep Learning & PyTorch', 0.90, 1 UNION ALL
    SELECT 'Data Structures & Algorithms', 0.80, 0 UNION ALL
    SELECT 'SQL & Databases', 0.65, 0 UNION ALL
    SELECT 'Git & GitHub', 0.65, 0
) x
JOIN careers c ON c.slug = 'ai-ml-engineer'
JOIN skills s ON s.name = x.sname;

-- Backend Software Engineer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Python' AS sname, 0.90 AS w, 1 AS core UNION ALL
    SELECT 'Flask / Django', 0.95, 1 UNION ALL
    SELECT 'REST APIs', 1.00, 1 UNION ALL
    SELECT 'SQL & Databases', 1.00, 1 UNION ALL
    SELECT 'Data Structures & Algorithms', 0.90, 1 UNION ALL
    SELECT 'System Design Basics', 0.85, 1 UNION ALL
    SELECT 'Git & GitHub', 0.80, 1 UNION ALL
    SELECT 'Linux Administration', 0.65, 0
) x
JOIN careers c ON c.slug = 'backend-software-engineer'
JOIN skills s ON s.name = x.sname;

-- Cloud / DevOps Engineer
-- Cloud / DevOps Engineer
INSERT INTO career_skills (career_id, skill_id, weight, is_core)
SELECT c.id, s.id, x.w, x.core
FROM (
    SELECT 'Linux Administration' AS sname, 1.00 AS w, 1 AS core UNION ALL
    SELECT 'Docker & Containers', 1.00, 1 UNION ALL
    SELECT 'CI/CD & Automation', 1.00, 1 UNION ALL
    SELECT 'Cloud Platforms (AWS / Azure)', 1.00, 1 UNION ALL
    SELECT 'Networking Fundamentals', 0.85, 1 UNION ALL
    SELECT 'Git & GitHub', 0.85, 1 UNION ALL
    SELECT 'Python', 0.70, 0
) AS x
JOIN careers c ON c.slug = 'cloud-devops-engineer'
JOIN skills s ON s.name = x.sname;

-- 4. Assessment Questions (Steps 1, 3, 4, 5 — Step 2 is Current Skills from skills table)
INSERT INTO assessment_questions (step_order, dimension, question_text, helper_text, input_type, max_selections) VALUES
(1, 'interest', 'What are your main areas of interest?', 'Select up to 3 interests that excite you most.', 'multi', 3),
(3, 'education', 'What is your current education level?', 'Select the option that best matches your academic stage.', 'single', 1),
(4, 'workstyle', 'How do you prefer to work on projects?', 'Pick the working environment where you feel most productive.', 'single', 1),
(5, 'goal', 'What is your primary career goal after graduation?', 'Choose the outcome that matters most to you right now.', 'single', 1);

-- 5. Assessment Options
-- Step 1: Interests
INSERT INTO assessment_options (question_id, label, option_value, icon_class)
SELECT id, x.label, x.val, x.icon FROM assessment_questions,
(
    SELECT 'Web & Software Building' AS label, 'int_web' AS val, 'bi-globe2' AS icon UNION ALL
    SELECT 'Data, Numbers & Analytics', 'int_data', 'bi-bar-chart-line' UNION ALL
    SELECT 'Design & Visual Creativity', 'int_design', 'bi-palette' UNION ALL
    SELECT 'Mobile Apps & Devices', 'int_mobile', 'bi-phone' UNION ALL
    SELECT 'Cyber Security & Privacy', 'int_security', 'bi-shield-lock' UNION ALL
    SELECT 'AI & Intelligent Systems', 'int_ai', 'bi-cpu' UNION ALL
    SELECT 'APIs, Servers & Architecture', 'int_backend', 'bi-hdd-stack' UNION ALL
    SELECT 'Cloud, Servers & Automation', 'int_cloud', 'bi-cloud-check'
) x
WHERE dimension = 'interest';

-- Step 3: Education
INSERT INTO assessment_options (question_id, label, option_value, icon_class)
SELECT id, x.label, x.val, x.icon FROM assessment_questions,
(
    SELECT 'High School / Intermediate (FSc / ICS)' AS label, 'edu_inter' AS val, 'bi-book' AS icon UNION ALL
    SELECT 'Bachelor Year 1-2 (CS / SE / IT)' , 'edu_bs_early', 'bi-mortarboard' UNION ALL
    SELECT 'Bachelor Year 3-4 (CS / SE / IT)', 'edu_bs_senior', 'bi-mortarboard-fill' UNION ALL
    SELECT 'Bachelor (Non-CS / Related Field)', 'edu_bs_other', 'bi-journal-bookmark' UNION ALL
    SELECT 'Graduate / Master Student', 'edu_ms', 'bi-award'
) x
WHERE dimension = 'education';

-- Step 4: Work Style
INSERT INTO assessment_options (question_id, label, option_value, icon_class)
SELECT id, x.label, x.val, x.icon FROM assessment_questions,
(
    SELECT 'Visual & Creative Problem Solving' AS label, 'ws_creative' AS val, 'bi-brush' AS icon UNION ALL
    SELECT 'Analytical & Research Focused', 'ws_analytical', 'bi-graph-up-arrow' UNION ALL
    SELECT 'Building End-to-End Products', 'ws_builder', 'bi-layers' UNION ALL
    SELECT 'Protecting & Auditing Systems', 'ws_defender', 'bi-shield-check' UNION ALL
    SELECT 'Automating Infrastructure & Reliability', 'ws_ops', 'bi-gear-wide-connected'
) x
WHERE dimension = 'workstyle';

-- Step 5: Goal
INSERT INTO assessment_options (question_id, label, option_value, icon_class)
SELECT id, x.label, x.val, x.icon FROM assessment_questions,
(
    SELECT 'Launch Fast & Freelance Globally' AS label, 'goal_freelance' AS val, 'bi-laptop' AS icon UNION ALL
    SELECT 'High-Impact Corporate Tech Role', 'goal_corporate', 'bi-building' UNION ALL
    SELECT 'Research, AI & Innovation Track', 'goal_research', 'bi-lightbulb' UNION ALL
    SELECT 'Work on User-Facing Products', 'goal_product', 'bi-stars' UNION ALL
    SELECT 'Specialize in Critical Infrastructure', 'goal_infra', 'bi-server'
) x
WHERE dimension = 'goal';

-- 6. Rule-Based Option -> Career Weights (0.00 to 1.00)
-- Interest Weights
INSERT INTO option_career_weights (option_id, career_id, score_weight)
SELECT o.id, c.id, x.w
FROM (
    SELECT 'int_web' AS oval, 'web-developer' AS slug, 1.00 AS w UNION ALL
    SELECT 'int_web', 'backend-software-engineer', 0.65 UNION ALL
    SELECT 'int_web', 'ui-ux-designer', 0.45 UNION ALL
    SELECT 'int_web', 'mobile-app-developer', 0.35 UNION ALL

    SELECT 'int_data', 'data-analyst', 1.00 UNION ALL
    SELECT 'int_data', 'ai-ml-engineer', 0.75 UNION ALL
    SELECT 'int_data', 'backend-software-engineer', 0.30 UNION ALL

    SELECT 'int_design', 'ui-ux-designer', 1.00 UNION ALL
    SELECT 'int_design', 'web-developer', 0.55 UNION ALL
    SELECT 'int_design', 'mobile-app-developer', 0.35 UNION ALL

    SELECT 'int_mobile', 'mobile-app-developer', 1.00 UNION ALL
    SELECT 'int_mobile', 'web-developer', 0.45 UNION ALL
    SELECT 'int_mobile', 'ui-ux-designer', 0.40 UNION ALL

    SELECT 'int_security', 'cyber-security-analyst', 1.00 UNION ALL
    SELECT 'int_security', 'cloud-devops-engineer', 0.55 UNION ALL
    SELECT 'int_security', 'backend-software-engineer', 0.35 UNION ALL

    SELECT 'int_ai', 'ai-ml-engineer', 1.00 UNION ALL
    SELECT 'int_ai', 'data-analyst', 0.70 UNION ALL
    SELECT 'int_ai', 'backend-software-engineer', 0.35 UNION ALL

    SELECT 'int_backend', 'backend-software-engineer', 1.00 UNION ALL
    SELECT 'int_backend', 'web-developer', 0.60 UNION ALL
    SELECT 'int_backend', 'cloud-devops-engineer', 0.50 UNION ALL

    SELECT 'int_cloud', 'cloud-devops-engineer', 1.00 UNION ALL
    SELECT 'int_cloud', 'cyber-security-analyst', 0.55 UNION ALL
    SELECT 'int_cloud', 'backend-software-engineer', 0.50
) x
JOIN assessment_options o ON o.option_value = x.oval
JOIN careers c ON c.slug = x.slug;

-- Education Weights (reflects typical entry readiness across computing roles)
INSERT INTO option_career_weights (option_id, career_id, score_weight)
SELECT o.id, c.id, x.w
FROM (
    SELECT 'edu_inter' AS oval, 'web-developer' AS slug, 0.85 AS w UNION ALL
    SELECT 'edu_inter', 'ui-ux-designer', 0.90 UNION ALL
    SELECT 'edu_inter', 'mobile-app-developer', 0.70 UNION ALL
    SELECT 'edu_inter', 'data-analyst', 0.65 UNION ALL
    SELECT 'edu_inter', 'backend-software-engineer', 0.55 UNION ALL
    SELECT 'edu_inter', 'cyber-security-analyst', 0.50 UNION ALL
    SELECT 'edu_inter', 'cloud-devops-engineer', 0.45 UNION ALL
    SELECT 'edu_inter', 'ai-ml-engineer', 0.40 UNION ALL

    SELECT 'edu_bs_early', 'web-developer', 0.90 UNION ALL
    SELECT 'edu_bs_early', 'ui-ux-designer', 0.90 UNION ALL
    SELECT 'edu_bs_early', 'mobile-app-developer', 0.80 UNION ALL
    SELECT 'edu_bs_early', 'data-analyst', 0.80 UNION ALL
    SELECT 'edu_bs_early', 'backend-software-engineer', 0.75 UNION ALL
    SELECT 'edu_bs_early', 'cyber-security-analyst', 0.65 UNION ALL
    SELECT 'edu_bs_early', 'cloud-devops-engineer', 0.60 UNION ALL
    SELECT 'edu_bs_early', 'ai-ml-engineer', 0.65 UNION ALL

    SELECT 'edu_bs_senior', 'web-developer', 0.95 UNION ALL
    SELECT 'edu_bs_senior', 'data-analyst', 0.95 UNION ALL
    SELECT 'edu_bs_senior', 'ui-ux-designer', 0.90 UNION ALL
    SELECT 'edu_bs_senior', 'mobile-app-developer', 0.90 UNION ALL
    SELECT 'edu_bs_senior', 'backend-software-engineer', 0.95 UNION ALL
    SELECT 'edu_bs_senior', 'cyber-security-analyst', 0.85 UNION ALL
    SELECT 'edu_bs_senior', 'cloud-devops-engineer', 0.85 UNION ALL
    SELECT 'edu_bs_senior', 'ai-ml-engineer', 0.90 UNION ALL

    SELECT 'edu_bs_other', 'ui-ux-designer', 0.90 UNION ALL
    SELECT 'edu_bs_other', 'data-analyst', 0.85 UNION ALL
    SELECT 'edu_bs_other', 'web-developer', 0.75 UNION ALL
    SELECT 'edu_bs_other', 'cyber-security-analyst', 0.60 UNION ALL
    SELECT 'edu_bs_other', 'mobile-app-developer', 0.55 UNION ALL
    SELECT 'edu_bs_other', 'backend-software-engineer', 0.50 UNION ALL
    SELECT 'edu_bs_other', 'cloud-devops-engineer', 0.50 UNION ALL
    SELECT 'edu_bs_other', 'ai-ml-engineer', 0.45 UNION ALL

    SELECT 'edu_ms', 'ai-ml-engineer', 1.00 UNION ALL
    SELECT 'edu_ms', 'data-analyst', 0.95 UNION ALL
    SELECT 'edu_ms', 'backend-software-engineer', 0.95 UNION ALL
    SELECT 'edu_ms', 'cyber-security-analyst', 0.90 UNION ALL
    SELECT 'edu_ms', 'cloud-devops-engineer', 0.90 UNION ALL
    SELECT 'edu_ms', 'web-developer', 0.85 UNION ALL
    SELECT 'edu_ms', 'mobile-app-developer', 0.85 UNION ALL
    SELECT 'edu_ms', 'ui-ux-designer', 0.80
) x
JOIN assessment_options o ON o.option_value = x.oval
JOIN careers c ON c.slug = x.slug;

-- Work Style Weights
INSERT INTO option_career_weights (option_id, career_id, score_weight)
SELECT o.id, c.id, x.w
FROM (
    SELECT 'ws_creative' AS oval, 'ui-ux-designer' AS slug, 1.00 AS w UNION ALL
    SELECT 'ws_creative', 'web-developer', 0.75 UNION ALL
    SELECT 'ws_creative', 'mobile-app-developer', 0.60 UNION ALL

    SELECT 'ws_analytical', 'data-analyst', 1.00 UNION ALL
    SELECT 'ws_analytical', 'ai-ml-engineer', 0.95 UNION ALL
    SELECT 'ws_analytical', 'cyber-security-analyst', 0.60 UNION ALL

    SELECT 'ws_builder', 'web-developer', 0.90 UNION ALL
    SELECT 'ws_builder', 'mobile-app-developer', 0.95 UNION ALL
    SELECT 'ws_builder', 'backend-software-engineer', 1.00 UNION ALL

    SELECT 'ws_defender', 'cyber-security-analyst', 1.00 UNION ALL
    SELECT 'ws_defender', 'cloud-devops-engineer', 0.65 UNION ALL
    SELECT 'ws_defender', 'backend-software-engineer', 0.45 UNION ALL

    SELECT 'ws_ops', 'cloud-devops-engineer', 1.00 UNION ALL
    SELECT 'ws_ops', 'backend-software-engineer', 0.70 UNION ALL
    SELECT 'ws_ops', 'cyber-security-analyst', 0.55
) x
JOIN assessment_options o ON o.option_value = x.oval
JOIN careers c ON c.slug = x.slug;

-- Primary Goal Weights (blended inside workstyle/preference dimension)
INSERT INTO option_career_weights (option_id, career_id, score_weight)
SELECT o.id, c.id, x.w
FROM (
    SELECT 'goal_freelance' AS oval, 'web-developer' AS slug, 1.00 AS w UNION ALL
    SELECT 'goal_freelance', 'ui-ux-designer', 0.95 UNION ALL
    SELECT 'goal_freelance', 'mobile-app-developer', 0.85 UNION ALL

    SELECT 'goal_corporate', 'backend-software-engineer', 0.95 UNION ALL
    SELECT 'goal_corporate', 'data-analyst', 0.90 UNION ALL
    SELECT 'goal_corporate', 'cloud-devops-engineer', 0.85 UNION ALL
    SELECT 'goal_corporate', 'cyber-security-analyst', 0.85 UNION ALL

    SELECT 'goal_research', 'ai-ml-engineer', 1.00 UNION ALL
    SELECT 'goal_research', 'data-analyst', 0.80 UNION ALL
    SELECT 'goal_research', 'cyber-security-analyst', 0.60 UNION ALL

    SELECT 'goal_product', 'ui-ux-designer', 0.95 UNION ALL
    SELECT 'goal_product', 'mobile-app-developer', 0.95 UNION ALL
    SELECT 'goal_product', 'web-developer', 0.90 UNION ALL

    SELECT 'goal_infra', 'cloud-devops-engineer', 1.00 UNION ALL
    SELECT 'goal_infra', 'cyber-security-analyst', 0.90 UNION ALL
    SELECT 'goal_infra', 'backend-software-engineer', 0.75
) x
JOIN assessment_options o ON o.option_value = x.oval
JOIN careers c ON c.slug = x.slug;

-- 7. Learning Roadmaps (5 Ordered Steps per Career = 40 Steps)
INSERT INTO roadmaps (career_id, step_order, title, description, estimated_duration)
SELECT c.id, x.step, x.title, x.descr, x.dur
FROM (
    -- Web Developer
    SELECT 'web-developer' AS slug, 1 AS step, 'HTML5 & CSS3 Foundations' AS title, 'Master semantic HTML, Flexbox, Grid, responsive layouts, and Bootstrap 5 components.' AS descr, '3 weeks' AS dur UNION ALL
    SELECT 'web-developer', 2, 'JavaScript Essentials', 'Learn DOM manipulation, ES6 syntax, events, fetch API, and asynchronous programming.', '4 weeks' UNION ALL
    SELECT 'web-developer', 3, 'Modern Frontend with React.js', 'Build reusable components, state management, routing, and responsive dashboards.', '5 weeks' UNION ALL
    SELECT 'web-developer', 4, 'Backend APIs & SQL Databases', 'Create REST APIs with Flask or Node.js and connect them securely to MySQL.', '4 weeks' UNION ALL
    SELECT 'web-developer', 5, 'Portfolio Projects & Deployment', 'Deploy 2-3 complete full-stack web apps using GitHub and cloud hosting.', '3 weeks' UNION ALL

    -- Data Analyst
    SELECT 'data-analyst', 1, 'Excel & Analytical Thinking', 'Master formulas, pivot tables, lookup functions, and structured data cleaning.', '2 weeks' UNION ALL
    SELECT 'data-analyst', 2, 'SQL for Data Analysis', 'Write joins, aggregations, subqueries, and window functions against relational databases.', '4 weeks' UNION ALL
    SELECT 'data-analyst', 3, 'Statistics & Probability Basics', 'Understand distributions, hypothesis testing, correlation, and KPI framing.', '3 weeks' UNION ALL
    SELECT 'data-analyst', 4, 'Python with Pandas & NumPy', 'Automate cleaning, exploratory data analysis, and feature summaries with Jupyter.', '4 weeks' UNION ALL
    SELECT 'data-analyst', 5, 'Dashboards & Storytelling', 'Build interactive Power BI or Tableau dashboards backed by real business case studies.', '3 weeks' UNION ALL

    -- UI/UX Designer
    SELECT 'ui-ux-designer', 1, 'Design Principles & Visual Hierarchy', 'Study typography, spacing, color contrast, accessibility, and grid systems.', '2 weeks' UNION ALL
    SELECT 'ui-ux-designer', 2, 'User Research & Journey Mapping', 'Conduct interviews, define personas, user flows, and usability pain points.', '3 weeks' UNION ALL
    SELECT 'ui-ux-designer', 3, 'Wireframing & Information Architecture', 'Turn requirements into low-fidelity sketches and structured navigation maps.', '2 weeks' UNION ALL
    SELECT 'ui-ux-designer', 4, 'Figma Components & Interactive Prototypes', 'Build reusable design systems, auto-layout screens, and clickable prototypes.', '4 weeks' UNION ALL
    SELECT 'ui-ux-designer', 5, 'Usability Testing & Case Studies', 'Test prototypes with real users and publish 3 detailed portfolio case studies.', '3 weeks' UNION ALL

    -- Mobile App Developer
    SELECT 'mobile-app-developer', 1, 'Programming & OOP Foundations', 'Build fluency in Dart or Kotlin along with data structures and clean architecture.', '3 weeks' UNION ALL
    SELECT 'mobile-app-developer', 2, 'Flutter UI & Navigation', 'Craft responsive cross-platform layouts, forms, lists, and multi-screen navigation.', '4 weeks' UNION ALL
    SELECT 'mobile-app-developer', 3, 'State Management & Local Storage', 'Manage app state predictably and persist offline data with SQLite or SharedPrefs.', '4 weeks' UNION ALL
    SELECT 'mobile-app-developer', 4, 'REST APIs & Authentication', 'Integrate backend JSON APIs, token authentication, error handling, and push alerts.', '4 weeks' UNION ALL
    SELECT 'mobile-app-developer', 5, 'Testing & Play Store Release', 'Profile app performance, write widget tests, and package a production release build.', '3 weeks' UNION ALL

    -- Cyber Security Analyst
    SELECT 'cyber-security-analyst', 1, 'Networking & TCP/IP Core', 'Learn OSI model, DNS, HTTP/HTTPS, routing, firewalls, and packet inspection.', '4 weeks' UNION ALL
    SELECT 'cyber-security-analyst', 2, 'Linux & Command-Line Proficiency', 'Practice permissions, processes, bash scripting, log reading, and SSH hardening.', '3 weeks' UNION ALL
    SELECT 'cyber-security-analyst', 3, 'Web & Application Security (OWASP)', 'Study SQL injection, XSS, CSRF, broken authentication, and secure coding fixes.', '4 weeks' UNION ALL
    SELECT 'cyber-security-analyst', 4, 'Threat Monitoring & Lab Practice', 'Work through defensive labs, SIEM alerts, and structured incident response steps.', '4 weeks' UNION ALL
    SELECT 'cyber-security-analyst', 5, 'Certifications & Security Reports', 'Prepare for CompTIA Security+ and document responsible vulnerability assessments.', '4 weeks' UNION ALL

    -- AI / Machine Learning Engineer
    SELECT 'ai-ml-engineer', 1, 'Python & Linear Algebra Refresher', 'Strengthen Python scripting alongside vectors, matrices, probability, and calculus.', '4 weeks' UNION ALL
    SELECT 'ai-ml-engineer', 2, 'Data Wrangling & Visualization', 'Use Pandas, NumPy, and Matplotlib to explore, clean, and visualize real datasets.', '3 weeks' UNION ALL
    SELECT 'ai-ml-engineer', 3, 'Classical ML with Scikit-learn', 'Train regression, classification, and clustering models with proper validation metrics.', '5 weeks' UNION ALL
    SELECT 'ai-ml-engineer', 4, 'Deep Learning & PyTorch Fundamentals', 'Understand neural networks, embeddings, transfer learning, and NLP basics.', '5 weeks' UNION ALL
    SELECT 'ai-ml-engineer', 5, 'Model Serving & Responsible AI', 'Expose trained models through Flask APIs and evaluate bias, latency, and drift.', '3 weeks' UNION ALL

    -- Backend Software Engineer
    SELECT 'backend-software-engineer', 1, 'Core Language & Data Structures', 'Deepen Python or Java proficiency with algorithms, complexity, and OOP patterns.', '4 weeks' UNION ALL
    SELECT 'backend-software-engineer', 2, 'Relational Databases & SQL Tuning', 'Design normalized schemas, indexes, transactions, and parameterized queries.', '4 weeks' UNION ALL
    SELECT 'backend-software-engineer', 3, 'REST APIs & Framework Architecture', 'Build modular Flask/Django APIs with validation, auth middleware, and clean errors.', '4 weeks' UNION ALL
    SELECT 'backend-software-engineer', 4, 'Security, Caching & Testing', 'Implement password hashing, RBAC, caching basics, and automated integration tests.', '3 weeks' UNION ALL
    SELECT 'backend-software-engineer', 5, 'System Design & Production Readiness', 'Learn logging, rate limiting, scaling fundamentals, and containerized deployment.', '4 weeks' UNION ALL

    -- Cloud / DevOps Engineer
    SELECT 'cloud-devops-engineer', 1, 'Linux Servers & Networking Basics', 'Configure virtual machines, SSH keys, systemd services, DNS, and reverse proxies.', '4 weeks' UNION ALL
    SELECT 'cloud-devops-engineer', 2, 'Git Workflows & Shell Automation', 'Automate routine tasks using Bash/Python scripts and structured Git branching.', '3 weeks' UNION ALL
    SELECT 'cloud-devops-engineer', 3, 'Containers with Docker', 'Write Dockerfiles, manage multi-container apps with Compose, and optimize images.', '4 weeks' UNION ALL
    SELECT 'cloud-devops-engineer', 4, 'CI/CD Pipelines (GitHub Actions)', 'Automate linting, testing, builds, and safe deployments on every push.', '3 weeks' UNION ALL
    SELECT 'cloud-devops-engineer', 5, 'Cloud Architecture & Monitoring', 'Deploy services on AWS/Azure with IAM least privilege, backups, and health alerts.', '4 weeks'
) x
JOIN careers c ON c.slug = x.slug;

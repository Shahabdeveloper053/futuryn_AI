USE futuryn_ai;

-- ============================================================================
-- Futuryn AI - Normalized MySQL Database Schema
-- Compatible with MySQL 8.x and MariaDB 10.4+ (XAMPP)
-- ============================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS user_progress;
DROP TABLE IF EXISTS roadmaps;
DROP TABLE IF EXISTS user_career;
DROP TABLE IF EXISTS assessment_answers;
DROP TABLE IF EXISTS assessments;
DROP TABLE IF EXISTS option_career_weights;
DROP TABLE IF EXISTS assessment_options;
DROP TABLE IF EXISTS assessment_questions;
DROP TABLE IF EXISTS user_skills;
DROP TABLE IF EXISTS career_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS careers;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. Users (Students and future Admins)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') NOT NULL DEFAULT 'student',
    education_level VARCHAR(80) DEFAULT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Careers Catalog
CREATE TABLE careers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(60) NOT NULL,
    description TEXT NOT NULL,
    job_outlook TEXT NOT NULL,
    avg_salary_range VARCHAR(80) DEFAULT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Skills Master Table
CREATE TABLE skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Career-to-Skill Requirements (drives Skill Gap Analysis & Skill Score)
CREATE TABLE career_skills (
    career_id INT NOT NULL,
    skill_id INT NOT NULL,
    weight DECIMAL(4,2) NOT NULL DEFAULT 1.00,
    is_core TINYINT(1) NOT NULL DEFAULT 1,
    PRIMARY KEY (career_id, skill_id),
    CONSTRAINT fk_cs_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE,
    CONSTRAINT fk_cs_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. User's Self-Reported Current Skills
CREATE TABLE user_skills (
    user_id INT NOT NULL,
    skill_id INT NOT NULL,
    PRIMARY KEY (user_id, skill_id),
    CONSTRAINT fk_us_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_us_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Assessment Questions (Steps 1, 3, 4, 5; Step 2 selects from skills table)
CREATE TABLE assessment_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    step_order INT NOT NULL UNIQUE,
    dimension ENUM('interest', 'education', 'workstyle', 'goal') NOT NULL,
    question_text VARCHAR(255) NOT NULL,
    helper_text VARCHAR(180) DEFAULT NULL,
    input_type ENUM('single', 'multi') NOT NULL DEFAULT 'single',
    max_selections INT NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Options for each Assessment Question
CREATE TABLE assessment_options (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_id INT NOT NULL,
    label VARCHAR(100) NOT NULL,
    option_value VARCHAR(60) NOT NULL UNIQUE,
    icon_class VARCHAR(60) DEFAULT 'bi-circle',
    CONSTRAINT fk_ao_question FOREIGN KEY (question_id) REFERENCES assessment_questions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Rule-Based Scoring Weights (Option -> Career relevance 0.00 to 1.00)
CREATE TABLE option_career_weights (
    option_id INT NOT NULL,
    career_id INT NOT NULL,
    score_weight DECIMAL(4,2) NOT NULL DEFAULT 0.00,
    PRIMARY KEY (option_id, career_id),
    CONSTRAINT fk_ocw_option FOREIGN KEY (option_id) REFERENCES assessment_options(id) ON DELETE CASCADE,
    CONSTRAINT fk_ocw_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Completed Assessment Sessions
CREATE TABLE assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    education_level VARCHAR(80) DEFAULT NULL,
    submitted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_assessments_user_time (user_id, submitted_at),
    CONSTRAINT fk_assess_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Individual Answers Selected in an Assessment
CREATE TABLE assessment_answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    assessment_id INT NOT NULL,
    question_id INT NOT NULL,
    option_id INT NOT NULL,
    CONSTRAINT fk_aa_assessment FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    CONSTRAINT fk_aa_question FOREIGN KEY (question_id) REFERENCES assessment_questions(id) ON DELETE CASCADE,
    CONSTRAINT fk_aa_option FOREIGN KEY (option_id) REFERENCES assessment_options(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. Computed Career Match Results per Assessment
CREATE TABLE user_career (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    assessment_id INT NOT NULL,
    career_id INT NOT NULL,
    match_score DECIMAL(5,2) NOT NULL,
    interest_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    skill_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    education_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    workstyle_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_assess_career (assessment_id, career_id),
    INDEX idx_uc_user_assess (user_id, assessment_id),
    CONSTRAINT fk_uc_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_uc_assessment FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    CONSTRAINT fk_uc_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. Ordered Learning Roadmaps per Career
CREATE TABLE roadmaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    career_id INT NOT NULL,
    step_order INT NOT NULL,
    title VARCHAR(120) NOT NULL,
    description TEXT NOT NULL,
    estimated_duration VARCHAR(50) DEFAULT '2-4 weeks',
    UNIQUE KEY uq_career_step (career_id, step_order),
    CONSTRAINT fk_rm_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. Phase 2 Ready: Interactive User Roadmap Progress Tracking
CREATE TABLE user_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    roadmap_id INT NOT NULL,
    status ENUM('not_started', 'in_progress', 'completed') NOT NULL DEFAULT 'not_started',
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_user_roadmap (user_id, roadmap_id),
    CONSTRAINT fk_up_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_up_roadmap FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

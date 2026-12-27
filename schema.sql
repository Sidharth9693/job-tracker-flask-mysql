-- ============================================
-- schema.sql : File to create the database and tables
-- Run this entire file in MySQL Workbench or the terminal
-- ============================================

-- 1) Create the database (if it does not already exist)
CREATE DATABASE IF NOT EXISTS job_tracker_db;

-- 2) Use this database
USE job_tracker_db;

-- 3) users table: users who sign up are stored here
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,               -- unique ID for each user
    name VARCHAR(100) NOT NULL,                      -- user's name
    email VARCHAR(120) NOT NULL UNIQUE,              -- email (duplicates not allowed)
    password_hash VARCHAR(255) NOT NULL,             -- password hash (never store plain passwords)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP   -- when the account was created
);

-- 4) jobs table: applied jobs for each user
CREATE TABLE IF NOT EXISTS jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,               -- unique ID for the job
    user_id INT NOT NULL,                            -- which user owns this job (foreign key)
    company VARCHAR(150) NOT NULL,                   -- company name
    role VARCHAR(150) NOT NULL,                      -- job role (e.g., Python Developer)
    status ENUM('Applied','Interview','Offer','Rejected') DEFAULT 'Applied', -- current status
    applied_date DATE NOT NULL,                      -- date applied
    notes TEXT,                                      -- additional notes
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- delete the user's jobs if the user is deleted
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5) Sample user (if not already present, to avoid foreign key errors)
INSERT IGNORE INTO users (id, name, email, password_hash)
VALUES (1, 'Sidharth Kumar', 'sidharth.demo@example.com', 'placeholder_hash_replace_via_signup');

-- 6) Seed data for 10 IT companies (only insert if jobs for user_id = 1 are empty)
INSERT INTO jobs (user_id, company, role, status, applied_date, notes)
SELECT * FROM (
    SELECT 1 AS user_id, 'Tata Consultancy Services (TCS)' AS company, 'Assistant System Engineer' AS role, 'Applied' AS status, CURDATE() AS applied_date, 'TCS NextStep portal' AS notes
    UNION ALL SELECT 1, 'Infosys', 'Systems Engineer', 'Applied', CURDATE(), 'Fresher hiring track'
    UNION ALL SELECT 1, 'Wipro', 'Project Engineer', 'Applied', CURDATE(), 'Graduate / WILP track'
    UNION ALL SELECT 1, 'HCLTech', 'Graduate Engineer Trainee', 'Interview', CURDATE(), 'Engineering services'
    UNION ALL SELECT 1, 'Cognizant', 'Programmer Analyst Trainee', 'Applied', CURDATE(), 'GenC fresher track'
    UNION ALL SELECT 1, 'Capgemini', 'Software Analyst', 'Applied', CURDATE(), 'Off-campus application'
    UNION ALL SELECT 1, 'Accenture', 'Associate Software Engineer', 'Applied', CURDATE(), 'ASE role'
    UNION ALL SELECT 1, 'Tech Mahindra', 'Associate Software Engineer', 'Applied', CURDATE(), 'Software engineering'
    UNION ALL SELECT 1, 'Zoho Corporation', 'Software Developer', 'Applied', CURDATE(), 'Product-based role'
    UNION ALL SELECT 1, 'Amazon India', 'SDE / Data Associate', 'Applied', CURDATE(), 'Jobs portal'
) AS seed
WHERE NOT EXISTS (
    SELECT 1 FROM jobs WHERE user_id = 1
);
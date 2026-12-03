-- ============================================
-- Grow Branz Internal Management System
-- Database Schema SQL
-- ============================================

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS accounts_modulepermission;
DROP TABLE IF EXISTS accounts_user;

-- ============================================
-- Users Table
-- ============================================
CREATE TABLE accounts_user (
    id SERIAL PRIMARY KEY,
    password VARCHAR(128) NOT NULL,
    last_login TIMESTAMP,
    is_superuser BOOLEAN DEFAULT FALSE NOT NULL,
    username VARCHAR(150) NOT NULL UNIQUE,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    is_staff BOOLEAN DEFAULT FALSE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    date_joined TIMESTAMP NOT NULL,
    email VARCHAR(254) NOT NULL,
    role VARCHAR(10) DEFAULT 'employee' NOT NULL,
    date_format VARCHAR(20) DEFAULT 'DD/MM/YYYY' NOT NULL,
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata' NOT NULL,
    theme VARCHAR(5) DEFAULT 'light' NOT NULL,
    notifications_enabled BOOLEAN DEFAULT TRUE NOT NULL
);

-- ============================================
-- Module Permissions Table
-- ============================================
CREATE TABLE accounts_modulepermission (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    module VARCHAR(20) NOT NULL,
    can_view BOOLEAN DEFAULT FALSE NOT NULL,
    can_create BOOLEAN DEFAULT FALSE NOT NULL,
    can_edit BOOLEAN DEFAULT FALSE NOT NULL,
    can_delete BOOLEAN DEFAULT FALSE NOT NULL,
    can_export BOOLEAN DEFAULT FALSE NOT NULL,
    UNIQUE (user_id, module),
    FOREIGN KEY (user_id) REFERENCES accounts_user(id) ON DELETE CASCADE
);

-- ============================================
-- Insert Sample User
-- ============================================
-- Password hash for demonstration (in production, use proper bcrypt hashing)
-- For Django, you would generate this using: python manage.py createsuperuser
-- or using Django's make_password() function
INSERT INTO accounts_user (
    username,
    first_name,
    last_name,
    email,
    password,
    is_staff,
    is_superuser,
    is_active,
    date_joined,
    role,
    date_format,
    timezone,
    theme,
    notifications_enabled
) VALUES (
    'rajkumar',
    'Raj',
    'Kumar',
    'rajkumar@fuestech.com',
    'pbkdf2_sha256$260000$abcdefghijklmnopqrstuv$abcdefghijklmnopqrstuvwx', -- Placeholder hash
    true,
    true,
    true,
    CURRENT_TIMESTAMP,
    'owner',
    'DD/MM/YYYY',
    'Asia/Kolkata',
    'light',
    true
);

-- ============================================
-- Insert Default Module Permissions for the User
-- ============================================
-- Grant all permissions to the owner user for all modules
INSERT INTO accounts_modulepermission (user_id, module, can_view, can_create, can_edit, can_delete, can_export)
SELECT 1, module, true, true, true, true, true
FROM (SELECT 'personal' as module UNION
      SELECT 'crm' UNION
      SELECT 'marketing' UNION
      SELECT 'settings') AS modules;

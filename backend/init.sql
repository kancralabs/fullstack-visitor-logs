-- Initial database setup for visitor logs
-- This file is automatically executed when PostgreSQL container starts

-- Create some sample departments
CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    manager_name VARCHAR(100),
    manager_email VARCHAR(120),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample departments
INSERT INTO departments (name, description, manager_name, manager_email) VALUES 
    ('Human Resources', 'HR Department', 'Sarah Johnson', 'sarah.johnson@company.com'),
    ('Information Technology', 'IT Department', 'John Smith', 'john.smith@company.com'),
    ('Marketing', 'Marketing Department', 'Lisa Davis', 'lisa.davis@company.com'),
    ('Finance', 'Finance Department', 'Michael Brown', 'michael.brown@company.com'),
    ('Operations', 'Operations Department', 'Emma Wilson', 'emma.wilson@company.com')
ON CONFLICT (name) DO NOTHING;

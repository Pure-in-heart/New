-- Create database
CREATE DATABASE IF NOT EXISTS skills_portal;
USE skills_portal;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    location VARCHAR(100),
    gender ENUM('Male', 'Female', 'Other'),
    age INT,
    qualifications TEXT,
    skills TEXT,
    employment_status ENUM('Employed', 'Unemployed', 'Student', 'Self-Employed', 'Other'),
    registered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME NULL,
    is_admin BOOLEAN DEFAULT FALSE
);

-- Skills programs table
CREATE TABLE IF NOT EXISTS skills_programs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    duration VARCHAR(50),
    requirements TEXT,
    benefits TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Skills applications table
CREATE TABLE IF NOT EXISTS skills_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    program_id INT,
    documents JSON,
    status ENUM('Pending', 'Under Review', 'Approved', 'Rejected') DEFAULT 'Pending',
    applied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    reviewed_at DATETIME NULL,
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (program_id) REFERENCES skills_programs(id)
);

-- News table
CREATE TABLE IF NOT EXISTS news (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    category ENUM('Opportunities', 'Events', 'Updates', 'General'),
    image_path VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    author VARCHAR(100)
);

-- Insert sample skills programs
INSERT INTO skills_programs (name, description, category, duration, requirements, benefits) VALUES
('Digital Skills Training Program', 'Comprehensive digital literacy training covering essential computer skills, software applications, and online tools for the modern workplace.', 'Digital', '6 months', 'Basic education, Interest in technology', 'Certificate of Completion, Job placement assistance'),
('Technical Vocational Training', 'Hands-on technical training program focusing on practical skills in various vocational fields including electrical, mechanical, and construction trades.', 'Technical', '12 months', 'Grade 12 certificate, Physical fitness', 'NQF-aligned certificate, Industry recognition'),
('Entrepreneurship Development', 'Comprehensive entrepreneurship program covering business planning, financial management, marketing, and startup fundamentals.', 'Business', '4 months', 'Business idea, Basic numeracy', 'Business plan development, Mentorship support'),
('Professional Soft Skills', 'Develop essential workplace soft skills including communication, teamwork, problem-solving, and professional etiquette.', 'Soft Skills', '3 months', 'None', 'Enhanced employability, Professional development'),
('Hospitality & Tourism Training', 'Comprehensive training program for the hospitality and tourism industry, covering customer service, food safety, and tourism operations.', 'Vocational', '6 months', 'Grade 10 certificate, Good communication', 'CATHSSETA certificate, Industry placement'),
('Advanced IT & Coding', 'Advanced programming and IT skills training covering web development, database management, and software engineering principles.', 'Digital', '9 months', 'Basic computer knowledge, Logical thinking', 'MICT SETA certificate, Portfolio development');

-- Insert sample news
INSERT INTO news (title, content, category, author) VALUES
('New Digital Skills Program Launch', 'ELIDZ announces the expansion of its digital skills training program to include advanced coding and data analysis modules.', 'Updates', 'Admin'),
('Annual Skills Development Career Fair 2024', 'Join us for our annual career fair connecting skilled graduates with leading employers in the Eastern Cape region.', 'Events', 'Admin'),
('New Industry Partnership for Technical Training', 'ELIDZ partners with leading manufacturing companies to enhance technical vocational training programs.', 'Updates', 'Admin'),
('Skills Development Scholarship Program Opens', 'Applications now open for fully-funded scholarships in various skills development programs for 2024 intake.', 'Opportunities', 'Admin'),
('Free Entrepreneurship Workshop Series', 'Join our monthly workshops covering business planning, financial management, and startup fundamentals.', 'Events', 'Admin'),
('2023 Skills Program Graduation Ceremony', 'Celebrating the success of over 300 graduates from our skills development programs in 2023.', 'Updates', 'Admin');

-- Create admin user
INSERT INTO users (name, surname, email, password, is_admin) VALUES 
('Admin', 'User', 'admin@elidz.co.za', 'admin123', TRUE);
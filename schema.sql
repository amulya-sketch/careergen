CREATE DATABASE IF NOT EXISTS career_guidance;
USE career_guidance;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS roadmaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT,
    step_number INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS resources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT,
    title VARCHAR(200) NOT NULL,
    url VARCHAR(255) NOT NULL,
    type VARCHAR(50), -- e.g., YouTube, Course, Article
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS contact_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample categories
INSERT INTO categories (name, description) VALUES
('Information Technology', 'Build systems, manage networks, and secure data.'),
('Software Engineering', 'Design, develop, and maintain software applications.'),
('Medical', 'Healthcare professions focused on diagnosing and treating patients.'),
('Business', 'Manage organizations, analyze markets, and drive growth.'),
('Data Scientist', 'Extract insights from complex data to solve business problems.'),
('Digital Marketing', 'Promote products and brands through digital channels.');

-- Insert sample roadmaps for Software Engineering (ID: 2)
INSERT INTO roadmaps (category_id, step_number, title, description) VALUES
(2, 1, 'Learn Basics of Programming', 'Start with a foundational language like Python, Java, or C++. Understand variables, loops, conditionals, and functions.'),
(2, 2, 'Data Structures & Algorithms', 'Master arrays, linked lists, trees, graphs, and sorting/searching algorithms. Practice on LeetCode or HackerRank.'),
(2, 3, 'Version Control (Git & GitHub)', 'Learn how to track changes, collaborate with others, and manage code repositories.'),
(2, 4, 'Build Projects', 'Apply your skills by building practical applications (e.g., calculators, to-do lists, simple web apps).'),
(2, 5, 'Learn Web Technologies', 'Understand HTML, CSS, JavaScript, and a backend framework (e.g., Node.js, Django, Spring Boot).'),
(2, 6, 'System Design Basics', 'Learn about scalability, databases, APIs, and microservices architecture.');

-- Insert sample resources for Software Engineering (ID: 2)
INSERT INTO resources (category_id, title, url, type) VALUES
(2, 'CS50: Introduction to Computer Science', 'https://cs50.harvard.edu/x/2024/', 'Course'),
(2, 'NeetCode - DSA Practice', 'https://neetcode.io/', 'Website'),
(2, 'Git and GitHub for Beginners', 'https://www.youtube.com/watch?v=RGOj5yH7evk', 'YouTube'),
(2, 'Full Stack Developer Roadmap', 'https://roadmap.sh/full-stack', 'Website');

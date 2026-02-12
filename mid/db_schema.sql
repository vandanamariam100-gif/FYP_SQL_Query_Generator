-- DATABASE SCHEMA FOR NL_SQL ASSISTANT
-- Person 1: Please run this SQL in your MySQL Workbench / PHPMyAdmin

CREATE DATABASE IF NOT EXISTS nl_sql_db;
USE nl_sql_db;

-- Hum table ka naam simple 'Employees' rakh rahe hain
-- Columns ke naam wohi hain jo aam English mein bole jate hain
CREATE TABLE IF NOT EXISTS Employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(255),
    Age INT,
    Salary INT,
    City VARCHAR(255),
    Department VARCHAR(255),
    Joining_Date DATE
);

-- Dummy Data for Testing (Taaki table khali na ho)
INSERT INTO Employees (Name, Age, Salary, City, Department, Joining_Date) VALUES
('Ali Khan', 25, 50000, 'Lahore', 'IT', '2023-01-10'),
('Sara Ahmed', 30, 80000, 'Karachi', 'HR', '2022-05-15'),
('John Doe', 45, 120000, 'New York', 'Finance', '2020-03-20'),
('Ayesha Malik', 28, 60000, 'Islamabad', 'IT', '2023-07-01'),
('Mike Ross', 35, 95000, 'London', 'Legal', '2019-11-11');
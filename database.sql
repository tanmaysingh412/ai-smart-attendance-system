CREATE DATABASE IF NOT EXISTS attendance_system;
USE attendance_system;

CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(150) NOT NULL,
    branch VARCHAR(150) NOT NULL,
    semester VARCHAR(50) NOT NULL,
    teacher_name VARCHAR(150) NOT NULL,
    date_time DATETIME NOT NULL,
    INDEX idx_attendance_branch_date (branch, date_time)
);

-- HUKU FARM DATABASE INITIALIZATION
-- Run: mysql -u root -p huku_farm < init.sql

-- Drop existing tables
DROP TABLE IF EXISTS maxweb_hatchery;
DROP TABLE IF EXISTS maxweb_house_outputs;
DROP TABLE IF EXISTS maxweb_house_inputs;
DROP TABLE IF EXISTS maxweb_ross308_standards;
DROP TABLE IF EXISTS maxweb_users;
DROP TABLE IF EXISTS maxweb_employee;
DROP TABLE IF EXISTS maxweb_dept;
DROP TABLE IF EXISTS maxweb_houses;

-- Create Houses table
CREATE TABLE maxweb_houses (
    House_ID INT AUTO_INCREMENT PRIMARY KEY,
    House_Name VARCHAR(50) NOT NULL UNIQUE,
    Location VARCHAR(100)
) ENGINE=InnoDB;

-- Create Users table
CREATE TABLE maxweb_users (
    uid INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin','user') DEFAULT 'user',
    House_ID INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE SET NULL
) ENGINE=InnoDB;

-- Create House Inputs table
CREATE TABLE maxweb_house_inputs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    House_ID INT NOT NULL,
    Date DATE NOT NULL,
    Age INT,
    Feed DECIMAL(10,2),
    Pullet_Placed INT,
    Pullet_Mort INT DEFAULT 0,
    Pullet_Cull INT DEFAULT 0,
    Pullet_SexingError INT DEFAULT 0,
    Cockrel_Placed INT,
    Cockrel_Mort INT DEFAULT 0,
    Cockrel_Cull INT DEFAULT 0,
    Cockrel_SexingError INT DEFAULT 0,
    FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Create House Outputs table
CREATE TABLE maxweb_house_outputs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    House_ID INT NOT NULL,
    Date DATE NOT NULL,
    Age INT,
    Hatching_Eggs INT DEFAULT 0,
    B_Grade INT DEFAULT 0,
    Mis_Shaped INT DEFAULT 0,
    Large_Eggs INT DEFAULT 0,
    Floor_Eggs INT DEFAULT 0,
    Small_Eggs INT DEFAULT 0,
    Chipped_Eggs INT DEFAULT 0,
    Cracked_Eggs INT DEFAULT 0,
    Bin_Eggs INT DEFAULT 0,
    Plastic_Dirty INT DEFAULT 0,
    Soft_Shelled INT DEFAULT 0,
    Egg_Weight_g DECIMAL(5,2),
    FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Create Hatchery table
CREATE TABLE maxweb_hatchery (
    id INT AUTO_INCREMENT PRIMARY KEY,
    Hatchery_ID VARCHAR(50),
    Date DATE NOT NULL,
    Week_Age INT,
    House_ID INT,
    Eggs_Received INT DEFAULT 0,
    Eggs_Set INT DEFAULT 0,
    Eggs_Fertile INT DEFAULT 0,
    Eggs_Hatched INT DEFAULT 0,
    Chicks_Produced INT DEFAULT 0,
    Notes TEXT,
    FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE SET NULL
) ENGINE=InnoDB;

-- Create Ross 308 Standards table
CREATE TABLE maxweb_ross308_standards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    Age_Weeks INT NOT NULL UNIQUE,
    Hen_Housed_Pct DECIMAL(5,2),
    Eggs_Bird_Cum DECIMAL(6,2),
    HE_Bird_Cum DECIMAL(6,2),
    HE_Util_Cum DECIMAL(5,2),
    Egg_Weight_g DECIMAL(5,2)
) ENGINE=InnoDB;

-- Create Department table
CREATE TABLE maxweb_dept (
    Dept_ID INT AUTO_INCREMENT PRIMARY KEY,
    Dept_Name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- Create Employee table
CREATE TABLE maxweb_employee (
    Emp_ID INT AUTO_INCREMENT PRIMARY KEY,
    Emp_Name VARCHAR(100) NOT NULL,
    Dept_ID INT,
    Position VARCHAR(100),
    Hire_Date DATE,
    Salary DECIMAL(10,2),
    FOREIGN KEY (Dept_ID) REFERENCES maxweb_dept(Dept_ID) ON DELETE SET NULL
) ENGINE=InnoDB;

-- =====================
-- INSERT SAMPLE DATA
-- =====================

-- Houses
INSERT INTO maxweb_houses (House_Name, Location) VALUES 
('House A', 'North Section'),
('House B', 'South Section'),
('House C', 'East Section');

-- Users (password hash for 'admin123' and 'user123' with salt 'fn607')
-- admin123 hash: MD5('fn607admin123')
-- user123 hash: MD5('fn607user123')
INSERT INTO maxweb_users (name, email, password, role, House_ID) VALUES 
('Administrator', 'admin@hukufarm.com', MD5('fn607admin123'), 'admin', NULL),
('House A User', 'usera@hukufarm.com', MD5('fn607user123'), 'user', 1),
('House B User', 'userb@hukufarm.com', MD5('fn607user123'), 'user', 2),
('House C User', 'userc@hukufarm.com', MD5('fn607user123'), 'user', 3);

-- Departments
INSERT INTO maxweb_dept (Dept_Name) VALUES 
('Production'),
('Maintenance'),
('Administration');

-- Employees
INSERT INTO maxweb_employee (Emp_Name, Dept_ID, Position, Hire_Date, Salary) VALUES
('John Smith', 1, 'Farm Manager', '2020-01-15', 75000.00),
('Jane Doe', 1, 'Production Supervisor', '2021-03-20', 55000.00),
('Bob Wilson', 2, 'Maintenance Lead', '2019-06-10', 50000.00);

-- Ross 308 Standards (weeks 24-45)
INSERT INTO maxweb_ross308_standards (Age_Weeks, Hen_Housed_Pct, Eggs_Bird_Cum, HE_Bird_Cum, HE_Util_Cum, Egg_Weight_g) VALUES
(24, 5.00, 0.35, 0.30, 85.71, 48.0),
(25, 35.00, 2.80, 2.45, 87.50, 49.5),
(26, 65.00, 7.35, 6.55, 89.12, 51.0),
(27, 80.00, 12.95, 11.70, 90.35, 52.5),
(28, 85.00, 18.90, 17.25, 91.27, 54.0),
(29, 86.00, 24.92, 22.90, 91.89, 55.0),
(30, 86.50, 30.98, 28.60, 92.32, 56.0),
(31, 86.00, 37.00, 34.25, 92.57, 57.0),
(32, 85.50, 42.99, 39.85, 92.69, 57.8),
(33, 85.00, 48.94, 45.40, 92.76, 58.5),
(34, 84.00, 54.82, 50.90, 92.85, 59.0),
(35, 83.00, 60.63, 56.30, 92.86, 59.5),
(36, 82.00, 66.37, 61.65, 92.89, 60.0),
(37, 81.00, 72.04, 66.90, 92.87, 60.5),
(38, 80.00, 77.64, 72.10, 92.86, 61.0),
(39, 79.00, 83.17, 77.20, 92.82, 61.3),
(40, 78.00, 88.63, 82.25, 92.80, 61.6),
(41, 77.00, 94.02, 87.20, 92.74, 61.8),
(42, 76.00, 99.34, 92.10, 92.71, 62.0),
(43, 74.50, 104.56, 96.90, 92.67, 62.2),
(44, 73.00, 109.67, 101.60, 92.64, 62.4),
(45, 71.50, 114.68, 106.20, 92.60, 62.5);

-- Sample House A Inputs (Week 24-30)
INSERT INTO maxweb_house_inputs (House_ID, Date, Age, Feed, Pullet_Placed, Pullet_Mort, Pullet_Cull, Cockrel_Placed, Cockrel_Mort) VALUES
(1, '2024-01-01', 24, 125.5, 5000, 2, 0, 500, 0),
(1, '2024-01-08', 25, 130.0, NULL, 3, 1, NULL, 1),
(1, '2024-01-15', 26, 135.5, NULL, 2, 0, NULL, 0),
(1, '2024-01-22', 27, 140.0, NULL, 4, 1, NULL, 1),
(1, '2024-01-29', 28, 142.5, NULL, 2, 0, NULL, 0),
(1, '2024-02-05', 29, 145.0, NULL, 3, 1, NULL, 0),
(1, '2024-02-12', 30, 147.5, NULL, 2, 0, NULL, 1);

-- Sample House A Outputs (Week 24-30)
INSERT INTO maxweb_house_outputs (House_ID, Date, Age, Hatching_Eggs, B_Grade, Mis_Shaped, Floor_Eggs, Small_Eggs, Egg_Weight_g) VALUES
(1, '2024-01-01', 24, 200, 20, 5, 10, 15, 48.5),
(1, '2024-01-08', 25, 1500, 100, 25, 50, 75, 49.8),
(1, '2024-01-15', 26, 2800, 180, 45, 80, 95, 51.2),
(1, '2024-01-22', 27, 3500, 220, 55, 100, 80, 52.8),
(1, '2024-01-29', 28, 3800, 240, 60, 110, 70, 54.2),
(1, '2024-02-05', 29, 3850, 245, 58, 105, 65, 55.1),
(1, '2024-02-12', 30, 3900, 250, 55, 100, 60, 56.3);

-- Sample Hatchery Data
INSERT INTO maxweb_hatchery (Hatchery_ID, Date, Week_Age, House_ID, Eggs_Received, Eggs_Set, Eggs_Fertile, Eggs_Hatched, Chicks_Produced, Notes) VALUES
('HATCH-001', '2024-01-20', 26, 1, 2800, 2750, 2600, 2450, 2400, 'Good hatch rate'),
('HATCH-002', '2024-01-27', 27, 1, 3500, 3400, 3250, 3100, 3050, 'Normal production'),
('HATCH-003', '2024-02-03', 28, 1, 3800, 3700, 3550, 3400, 3350, 'Excellent results');

SELECT 'Database initialized successfully!' as Status;

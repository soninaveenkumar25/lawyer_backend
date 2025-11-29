CREATE DATABASE lawyer_network;
USE lawyer_network;
CREATE TABLE lawyers (
    lawyer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(15) NOT NULL,
    lawyer_type VARCHAR(50) NOT NULL,
    photo VARCHAR(255),
    location VARCHAR(100) NOT NULL,
    bar_council_no VARCHAR(50) NOT NULL
);
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(15) NOT NULL,
    case_type VARCHAR(50) NOT NULL,
    location VARCHAR(100) NOT NULL
);
INSERT INTO lawyers (name, mobile, lawyer_type, location, bar_council_no, photo)
VALUES 
('Raj Kumar', '9876543210', 'Criminal', 'Bangalore', 'BC12345', NULL),
('Priya Sharma', '9845123456', 'Civil', 'Mysore', 'BC67890', NULL),
('Amit Joshi', '9988776655', 'Property', 'Bangalore', 'BC11223', NULL);
INSERT INTO customers (name, mobile, case_type, location)
VALUES
('Anjali', '9001234567', 'Criminal', 'Bangalore'),
('Rohan', '7896543210', 'Civil', 'Mysore');
SELECT * FROM lawyers
WHERE location = 'Bangalore' AND lawyer_type = 'Criminal';
SELECT *
FROM lawyers
WHERE (location LIKE CONCAT('%', ?, '%') OR ? = '')
  AND (lawyer_type LIKE CONCAT('%', ?, '%') OR ? = '');





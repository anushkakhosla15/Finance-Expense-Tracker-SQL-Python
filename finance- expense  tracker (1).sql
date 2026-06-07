CREATE DATABASE finance_tracker;
USE finance_tracker;

-- USER table
CREATE TABLE user (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL
);

--  CATEGORY table
CREATE TABLE category (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT
);

-- TRANSACTION table
CREATE TABLE transaction (
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    category_id INT,
    type ENUM('Income', 'Expense') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    date DATE NOT NULL,
    note TEXT,
    FOREIGN KEY (user_id) REFERENCES user(user_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);

-- BUDGET table
CREATE TABLE budget (
    budget_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    category_id INT,
    month VARCHAR(20),
    limit_amount DECIMAL(10,2),
    FOREIGN KEY (user_id) REFERENCES user(user_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);
ALTER TABLE transaction
ADD COLUMN stock_amount DECIMAL(10,2) DEFAULT 0.00 AFTER amount;

-- emi table 
CREATE TABLE emi (
    emi_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    loan_name VARCHAR(100) NOT NULL,
    principal_amount DECIMAL(12,2) NOT NULL,
    emi_amount DECIMAL(12,2) NOT NULL,
    interest_rate DECIMAL(5,2) NOT NULL,
    total_installments INT NOT NULL,
    paid_installments INT DEFAULT 0,
    next_due_date DATE,
    FOREIGN KEY (user_id) REFERENCES user(user_id)
);

-- Income table 
CREATE TABLE income (
    income_id INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id INT NOT NULL,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    source VARCHAR(100), -- e.g., Salary, Freelance, Bonus
    amount DECIMAL(10,2) NOT NULL,
    date DATE NOT NULL,
    note TEXT,
    FOREIGN KEY (transaction_id) REFERENCES transaction(transaction_id),
    FOREIGN KEY (user_id) REFERENCES user(user_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);

-- investment table  
CREATE TABLE investment (
    investment_id INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id INT NOT NULL,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    investment_type VARCHAR(100), -- e.g., Stocks, Mutual Funds
    amount_invested DECIMAL(10,2) NOT NULL,
    current_value DECIMAL(10,2),
    date_of_investment DATE,
    note TEXT,
    FOREIGN KEY (transaction_id) REFERENCES transaction(transaction_id),
    FOREIGN KEY (user_id) REFERENCES user(user_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);

-- Expense table
CREATE TABLE expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id INT NOT NULL,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    expense_name VARCHAR(100),
    amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(50), -- e.g., Cash, Card, UPI
    date DATE NOT NULL,
    note TEXT,
    FOREIGN KEY (transaction_id) REFERENCES transaction(transaction_id),
    FOREIGN KEY (user_id) REFERENCES user(user_id),
    FOREIGN KEY (category_id) REFERENCES category(category_id)
);


show tables;


-- adding data

INSERT INTO user (name, email, password)
VALUES
('Anushka Sharma', 'anushka@example.com', '1234'),
('Rohit Mehta', 'rohit@example.com', 'abcd'),
('Priya Nair', 'priya@example.com', 'pass123'),
('Aman Verma', 'amanv@example.com', '12345'),
('Sanya Khanna', 'sanya.k@example.com', '5678'),
('Karan Patel', 'karan.patel@example.com', 'karan@1'),
('Nisha Gupta', 'nisha.g@example.com', 'nisha@12'),
('Ravi Iyer', 'ravi.iyer@example.com', 'ravi@2025'),
('Meera Das', 'meera.d@example.com', 'meera321'),
('Harsh Jain', 'harsh.jain@example.com', 'harsh#88'),
('Divya Singh', 'divya.singh@example.com', 'divya@pass'),
('Akash Yadav', 'akash.y@example.com', 'akash11'),
('Pooja Roy', 'pooja.roy@example.com', 'pooja@22'),
('Tanya Bhatia', 'tanya.b@example.com', 'tanya@pw'),
('Aditya Rao', 'aditya.rao@example.com', 'aditya007');

INSERT INTO category (name, description)
VALUES
('Salary', 'Monthly salary income'),
('Freelancing', 'Income from freelance projects'),
('Food', 'Daily food and groceries'),
('Bills', 'Electricity, water, phone bills'),
('Shopping', 'Clothing, accessories, and other items'),
('Investment', 'Money invested in stocks, mutual funds, etc.'),
('EMI', 'Loan EMI payments');

INSERT INTO transaction (user_id, category_id, type, amount, stock_amount, date, note)
VALUES
-- Anushka
(1, 1, 'Income', 50000.00, 0.00, '2025-10-01', 'Salary October'),
(1, 3, 'Expense', 2000.00, 0.00, '2025-10-04', 'Dinner + groceries'),
(1, 6, 'Expense', 0.00, 5000.00, '2025-10-10', 'Mutual fund SIP'),
-- Rohit
(2, 2, 'Income', 30000.00, 0.00, '2025-10-02', 'Freelance project'),
(2, 5, 'Expense', 2500.00, 0.00, '2025-10-06', 'Online shopping'),
-- Priya
(3, 1, 'Income', 60000.00, 0.00, '2025-10-01', 'Salary'),
(3, 4, 'Expense', 1800.00, 0.00, '2025-10-05', 'Electricity bill'),
-- Aman
(4, 1, 'Income', 45000.00, 0.00, '2025-10-03', 'Salary'),
(4, 3, 'Expense', 1600.00, 0.00, '2025-10-07', 'Food'),
-- Sanya
(5, 2, 'Income', 28000.00, 0.00, '2025-10-04', 'Freelance'),
(5, 5, 'Expense', 3100.00, 0.00, '2025-10-08', 'Shopping'),
-- Karan
(6, 1, 'Income', 52000.00, 0.00, '2025-10-01', 'Salary'),
(6, 3, 'Expense', 2200.00, 0.00, '2025-10-09', 'Dinner with friends'),
-- Nisha
(7, 1, 'Income', 48000.00, 0.00, '2025-10-02', 'Salary'),
(7, 4, 'Expense', 2100.00, 0.00, '2025-10-10', 'Mobile bill'),
-- Ravi
(8, 2, 'Income', 32000.00, 0.00, '2025-10-03', 'Freelance project'),
(8, 3, 'Expense', 1500.00, 0.00, '2025-10-11', 'Snacks + coffee'),
-- Meera
(9, 1, 'Income', 40000.00, 0.00, '2025-10-05', 'Salary'),
(9, 5, 'Expense', 3500.00, 0.00, '2025-10-12', 'Zara shopping'),
-- Harsh
(10, 1, 'Income', 55000.00, 0.00, '2025-10-06', 'Salary'),
(10, 4, 'Expense', 1900.00, 0.00, '2025-10-13', 'Electricity & phone'),
-- Divya
(11, 1, 'Income', 47000.00, 0.00, '2025-10-07', 'Salary'),
(11, 3, 'Expense', 1200.00, 0.00, '2025-10-14', 'Lunch & cafe'),
-- Akash
(12, 1, 'Income', 43000.00, 0.00, '2025-10-08', 'Salary'),
(12, 6, 'Expense', 0.00, 3000.00, '2025-10-15', 'Stock SIP'),
-- Pooja
(13, 1, 'Income', 51000.00, 0.00, '2025-10-09', 'Salary'),
(13, 5, 'Expense', 2800.00, 0.00, '2025-10-15', 'Shopping mall'),
-- Tanya
(14, 2, 'Income', 29000.00, 0.00, '2025-10-10', 'Freelancing'),
(14, 3, 'Expense', 1800.00, 0.00, '2025-10-16', 'Cafe + groceries'),
-- Aditya
(15, 1, 'Income', 56000.00, 0.00, '2025-10-11', 'Salary'),
(15, 4, 'Expense', 2000.00, 0.00, '2025-10-17', 'Bills + gas');

 -- Income
INSERT INTO income (transaction_id, user_id, category_id, source, amount, date, note)
SELECT transaction_id, user_id, category_id, 'Salary/Freelance', amount, date, note
FROM transaction WHERE type = 'Income';

-- Expenses
INSERT INTO expenses (transaction_id, user_id, category_id, expense_name, amount, payment_method, date, note)
SELECT transaction_id, user_id, category_id, 'General Expense', amount, 'UPI', date, note
FROM transaction WHERE type = 'Expense';


INSERT INTO investment (transaction_id, user_id, category_id, investment_type, amount_invested, current_value, date_of_investment, note)
VALUES
(3, 1, 6, 'Mutual Fund', 5000.00, 5300.00, '2025-10-10', 'SIP growth'),
(12, 12, 6, 'Stocks', 3000.00, 3100.00, '2025-10-15', 'Tata Elxsi SIP');


INSERT INTO emi (user_id, loan_name, principal_amount, emi_amount, interest_rate, total_installments, paid_installments, next_due_date)
VALUES
(1, 'Car Loan', 600000.00, 12000.00, 8.5, 60, 24, '2025-11-05'),
(4, 'Bike Loan', 90000.00, 4000.00, 10.0, 36, 10, '2025-11-10'),
(7, 'Home Loan', 1500000.00, 25000.00, 7.8, 120, 40, '2025-11-12'),
(10, 'Education Loan', 500000.00, 9500.00, 9.0, 60, 20, '2025-11-15');

select *from user;
select *from transaction;
select *from expenses;
# Employee Management and Leave Management System

## Database Design

### Database Name
employee_leave_management

### Database
MySQL

### Purpose
This database is used to manage employee information,
department details, user authentication, leave requests,
and employee leave balances.

## 1. Departments Table

| Column Name | Data Type | Constraints |
|---|---|---|
| department_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| department_name | VARCHAR(100) | UNIQUE, NOT NULL |
| description | VARCHAR(255) | NULL |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

## 2. Employees Table

| Column Name | Data Type | Constraints |
|---|---|---|
| employee_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| first_name | VARCHAR(50) | NOT NULL |
| last_name | VARCHAR(50) | NOT NULL |
| date_of_birth | DATE | NOT NULL |
| email | VARCHAR(100) | UNIQUE, NOT NULL |
| phone_number | VARCHAR(15) | UNIQUE |
| department_id | INT | FOREIGN KEY |
| job_title | VARCHAR(100) | NOT NULL |
| date_of_joining | DATE | NOT NULL |
| manager_id | INT | SELF-REFERENCING FOREIGN KEY, NULL |
| employment_status | VARCHAR(20) | NOT NULL |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

## 3. Users Table

| Column Name | Data Type | Constraints |
|---|---|---|
| user_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| employee_id | INT | FOREIGN KEY, UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| role | VARCHAR(20) | NOT NULL |
| is_active | BOOLEAN | DEFAULT TRUE |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

## 4. Leave Requests Table

| Column Name | Data Type | Constraints |
|---|---|---|
| leave_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| employee_id | INT | FOREIGN KEY, NOT NULL |
| leave_type | VARCHAR(30) | NOT NULL |
| start_date | DATE | NOT NULL |
| end_date | DATE | NOT NULL |
| total_days | INT | NOT NULL |
| reason | VARCHAR(255) | NOT NULL |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'Pending' |
| reviewed_by | INT | FOREIGN KEY, NULL |
| reviewed_at | TIMESTAMP | NULL |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

## 5. Leave Balances Table

| Column Name | Data Type | Constraints |
|---|---|---|
| employee_id | INT | PRIMARY KEY (COMPOSITE), FOREIGN KEY |
| leave_type | VARCHAR(30) | PRIMARY KEY (COMPOSITE) |
| total_balance | INT | NOT NULL |
| used_days | INT | NOT NULL, DEFAULT 0 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |
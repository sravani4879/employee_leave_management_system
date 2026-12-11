# Employee Management and Leave Management System

A backend REST API application built using Python, FastAPI, and MySQL to manage employee records, user authentication, role-based access, leave applications, approvals, and leave balances.

## Features

### Employee Management
- Create employee records.
- Retrieve employee details.
- Update employee information.
- Delete employee records.

### Authentication and Authorization
- JWT-based authentication.
- Password hashing using Argon2.
- Role-based access control.
- Supported roles: Employee, Manager, HR.

### Leave Management
- Employees can apply for leave.
- Employees can view their own leave history.
- Managers can view leave requests from their assigned team.
- Managers can approve or reject leave requests.
- HR can view all leave requests.
- HR can view employee leave balances.
- Automatic leave-day calculation.
- Leave balance validation.
- Overlapping leave request validation.
- Pending leave requests reserve available leave days.

## Technology Stack

- Python 3.13.2
- FastAPI
- MySQL
- SQLAlchemy
- Pydantic
- PyMySQL
- PyJWT
- Argon2
- Uvicorn
- Postman

## Database Design

Database name: `employee_leave_db`

The database contains five main tables:

1. `departments`
2. `employees`
3. `users`
4. `leave_requests`
5. `leave_balances`

Database documentation: [`database_design.md`](database_design.md)

ER Diagram: [`Employee Leave Management System – ER Diagram.drawio`](Employee%20Leave%20Management%20System%20%E2%80%93%20ER%20Diagram.drawio)

## Project Structure

```text
employee_leave_management_system/
│
├── app/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── database.py
├── database_design.md
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sravani4879/employee_leave_management_system.git
cd employee_leave_management_system
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Configure your own database connection and JWT secret values. Never commit `.env` or expose credentials.

### 6. Create the MySQL database

```sql
CREATE DATABASE employee_leave_db;
```

Configure the database tables according to `database_design.md`.

### 7. Run the application

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

After starting the application, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Modules

| Module | Main functionality |
|---|---|
| Authentication | Login and current-user details |
| Employees | Employee CRUD operations |
| Leave Applications | Apply and view personal leave requests |
| Team Leave | Manager review and team requests |
| HR Leave | View all requests and leave balances |

## Testing

The API has been manually tested using Postman.

Testing includes:

- Login and JWT authentication.
- Role-based access permissions.
- Employee leave applications.
- Leave approval and rejection.
- Leave balance calculations.
- Invalid date validation.
- Insufficient leave balance.
- Overlapping leave requests.
- Unauthorized access attempts.

## Security

- Passwords are stored as Argon2 hashes.
- JWT tokens are used for authentication.
- Role-based authorization restricts protected endpoints.
- Environment variables are used for sensitive configuration.

## Future Improvements

- Automated testing using Pytest.
- Frontend application.
- Deployment and production configuration.
- Email notifications for leave approvals and rejections.

## Author

Developed as a backend portfolio project using Python, FastAPI, and MySQL.
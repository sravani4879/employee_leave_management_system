# Employee Management & Leave Management System

A full-stack portfolio project for managing employee records and employee leave workflows. The application uses **FastAPI and MySQL** for the backend and **React + Vite** for the frontend.

## Features

### Employee
- Sign in using an employee account.
- View leave balances and personal leave requests.
- Submit leave requests and check their status.

### Manager
- View leave requests submitted by employees assigned to the manager's team.
- Approve or reject pending team leave requests.

### HR
- Create, view, update, and deactivate employee records.
- View all leave requests and employee leave balances.

### Backend rules and security
- JWT-based authentication and role-based access for Employee, Manager, and HR.
- Password hashing using Argon2.
- Leave-day calculation and leave-balance validation.
- Validation for overlapping leave requests.
- Pending requests reserve available leave days; approved requests update used leave days.
- Deactivation retains the employee record and disables the linked user account.

> **Current limitation:** Creating an employee from the HR form creates the employee record only. It does not automatically create a user login or password. User provisioning must be handled separately.

## Technology Stack

- **Backend:** Python 3.13, FastAPI, SQLAlchemy, Pydantic, Uvicorn
- **Database:** MySQL, PyMySQL
- **Authentication:** PyJWT, pwdlib / Argon2
- **Frontend:** React, Vite, JavaScript, CSS
- **Testing:** pytest, FastAPI TestClient
- **Tools:** VS Code, MySQL Workbench, Swagger UI, Git, GitHub

## Project Structure

```text
employee_leave_management_system/
├── app/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_auth_dependencies.py
│   └── test_security.py
├── frontend/
│   ├── public/
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       └── index.css
├── database.py
├── database_design.md
├── Employee Leave Management System – ER Diagram.drawio
├── requirements.txt
└── README.md
```

## Prerequisites

Install the following before setup:

- Python 3.13 or compatible version
- Node.js and npm
- MySQL Server
- Git

## Backend Setup

Run these commands from the project root.

1. Clone the repository and enter the folder:

   ```bash
   git clone https://github.com/sravani4879/employee_leave_management_system.git
   cd employee_leave_management_system
   ```

2. Create and activate a virtual environment.

   **Windows PowerShell:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install Python dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Create the MySQL database:

   ```sql
   CREATE DATABASE employee_leave_db;
   ```

5. Create a `.env` file in the project root. Add your own local values:

   ```dotenv
   DB_USER=your_mysql_username
   DB_PASSWORD=your_mysql_password
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=employee_leave_db

   SECRET_KEY=replace_with_a_random_secret_at_least_32_bytes_long
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

   Do not commit `.env` or share real credentials. `DB_PORT`, `ALGORITHM`, and `ACCESS_TOKEN_EXPIRE_MINUTES` have defaults in the application, but they may be specified as shown.

6. Create the required tables and initial department, employee, user, and leave-balance records in MySQL using the schema in [`database_design.md`](database_design.md). The repository currently documents the database design; it does not include an automated migration or seed-data script.

7. Start the backend:

   ```powershell
   python -m uvicorn app.main:app --reload
   ```

   Backend base URL: `http://127.0.0.1:8000`

   API documentation:
   - Swagger UI: `http://127.0.0.1:8000/docs`
   - ReDoc: `http://127.0.0.1:8000/redoc`

## Frontend Setup

Open a second terminal and run these commands:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite development URL shown in the terminal (typically `http://localhost:5173`). The frontend is configured to call the backend at `http://127.0.0.1:8000`. The backend CORS configuration currently allows `http://localhost:5173`.

To create a production build:

```powershell
npm run build
```

## Automated Tests

From the project root, with the virtual environment activated and dependencies installed:

```powershell
python -m pytest -v
```

The latest local test run for this project completed with **21 passed**. A Starlette/httpx deprecation warning was also reported; it did not cause a test failure.

## Manual Workflow Verification

The following browser workflows were manually checked during development:

- Employee submits a leave request and sees it in their request table.
- Manager sees the team request and approves it.
- Employee sees the updated `Approved` status.
- HR creates an employee, updates the job title, and deactivates the employee.
- HR views all leave requests and employee leave balances.

## Database Documentation

- [`database_design.md`](database_design.md) — tables, columns, and relationships.
- [`Employee Leave Management System – ER Diagram.drawio`](Employee%20Leave%20Management%20System%20%E2%80%93%20ER%20Diagram.drawio) — ER diagram source.

## Notes

- This is a local development / portfolio project. Deployment, production secrets management, and automated database migrations are not included.
- Keep the backend and frontend running in separate terminals while testing locally.
- Never commit database passwords, JWT secrets, access tokens, or real user credentials.

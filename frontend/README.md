# Frontend – Employee Leave Management System

React + Vite frontend for the Employee Management & Leave Management System.

## Requirements

- Node.js
- npm
- The FastAPI backend running at `http://127.0.0.1:8000`

## Setup

From this `frontend` directory:

```powershell
npm install
npm run dev
```

Open the local URL shown by Vite (typically `http://localhost:5173`).

## Production Build

```powershell
npm run build
```

The generated production files are written to `dist/`.

## Roles and screens

- **Employee:** view leave balances, apply for leave, and view personal requests.
- **Manager:** view team leave requests and approve or reject them.
- **HR:** manage employee records and view leave requests and balances.

The backend must be running and MySQL must be configured for login and API operations to work.

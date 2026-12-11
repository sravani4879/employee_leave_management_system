

from fastapi import FastAPI

import app.models

from app.routers.employee import router as employee_router
from app.routers.auth import router as auth_router
from app.routers.leave import router as leave_router

app = FastAPI(
    title="Employee Leave Management System",
    description="Backend API for employee and leave management",
    version="1.0.0"
)

app.include_router(employee_router)
app.include_router(auth_router)
app.include_router(leave_router)


@app.get("/")
def home():
    return {
        "message": "Employee Leave Management System API is running"
    }

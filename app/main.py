

from fastapi import FastAPI
import app.models

from app.routers.employee import router as employee_router

app = FastAPI(
    title="Employee Leave Management System",
    description="Backend API for employee and leave management",
    version="1.0.0"
)

app.include_router(employee_router)


@app.get("/")
def home():
    return {
        "message": "Employee Leave Management System API is running"
    }

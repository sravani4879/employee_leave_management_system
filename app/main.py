
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import app.models

from app.routers.employee import router as employee_router
from app.routers.auth import router as auth_router
from app.routers.leave import router as leave_router


app = FastAPI(
    title="Employee Leave Management System",
    description="Backend API for employee and leave management",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employee_router)
app.include_router(auth_router)
app.include_router(leave_router)


@app.get("/")
def home():
    return {
        "message": "Employee Leave Management System API is running"
    }

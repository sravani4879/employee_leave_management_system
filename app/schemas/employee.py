

from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class EmployeeCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    date_of_birth: date
    email: EmailStr
    phone_number: str | None = Field(default=None, max_length=15)
    department_id: int | None = None
    job_title: str = Field(min_length=1, max_length=100)
    date_of_joining: date
    manager_id: int | None = None
    employment_status: str = "Active"


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    first_name: str
    last_name: str
    date_of_birth: date
    email: EmailStr
    phone_number: str | None
    department_id: int | None
    job_title: str
    date_of_joining: date
    manager_id: int | None
    employment_status: str
    created_at: datetime | None

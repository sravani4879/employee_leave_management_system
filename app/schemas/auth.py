
from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    employee_id: int
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(pattern="^(Employee|Manager|HR)$")


class UserLogin(BaseModel):
    employee_id: int
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

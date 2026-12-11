

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, model_validator


class LeaveApply(BaseModel):
    leave_type: str = Field(min_length=1, max_length=30)
    start_date: date
    end_date: date
    reason: str = Field(min_length=1, max_length=255)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")
        return self


class LeaveReview(BaseModel):
    status: Literal["Approved", "Rejected"]


class LeaveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    leave_id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    total_days: int
    reason: str
    status: str
    reviewed_by: int | None
    reviewed_at: datetime | None
    created_at: datetime | None


class LeaveBalanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    leave_type: str
    total_balance: int
    used_days: int
    remaining_days: int

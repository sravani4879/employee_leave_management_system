
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    func
)

from database import Base


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    leave_id = Column(Integer, primary_key=True, autoincrement=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        nullable=False
    )

    leave_type = Column(String(30), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False)
    reason = Column(String(255), nullable=False)

    status = Column(
        String(20),
        nullable=False,
        server_default="Pending"
    )

    reviewed_by = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        nullable=True
    )

    reviewed_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )


class LeaveBalance(Base):
    __tablename__ = "leave_balances"

    employee_id = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        primary_key=True
    )

    leave_type = Column(
        String(30),
        primary_key=True
    )

    total_balance = Column(Integer, nullable=False)
    used_days = Column(Integer, nullable=False, default=0)

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )

    @property
    def remaining_days(self):
        return self.total_balance - self.used_days


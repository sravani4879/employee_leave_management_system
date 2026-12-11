from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, func

from database import Base


class Employee(Base):
    __tablename__ = "employees"

    employee_id = Column(Integer, primary_key=True, autoincrement=True)

    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)

    date_of_birth = Column(Date, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone_number = Column(String(15), unique=True, nullable=True)

    department_id = Column(
        Integer,
        ForeignKey("departments.department_id"),
        nullable=True
    )

    job_title = Column(String(100), nullable=False)
    date_of_joining = Column(Date, nullable=False)

    manager_id = Column(
        Integer,
        ForeignKey("employees.employee_id"),
        nullable=True
    )

    employment_status = Column(String(20), nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )
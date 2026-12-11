
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from app.models.employee import Employee
from app.models.user import User
from app.schemas.employee import EmployeeCreate, EmployeeResponse
from app.services.auth_dependencies import require_role


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


# 1. CREATE EMPLOYEE - HR ONLY
@router.post(
    "/",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("HR"))
):
    try:
        new_employee = Employee(**employee_data.model_dump())

        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)

        return new_employee

    except Exception as error:
        db.rollback()
        print("ACTUAL POST ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to create employee"
        )


# 2. GET ALL EMPLOYEES - HR ONLY
@router.get(
    "/",
    response_model=list[EmployeeResponse]
)
def get_all_employees(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("HR"))
):
    return db.query(Employee).all()


# 3. GET EMPLOYEE BY ID - HR ONLY
@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse
)
def get_employee_by_id(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("HR"))
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# 4. UPDATE EMPLOYEE - HR ONLY
@router.put(
    "/{employee_id}",
    response_model=EmployeeResponse
)
def update_employee(
    employee_id: int,
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("HR"))
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    try:
        update_data = employee_data.model_dump()

        for key, value in update_data.items():
            setattr(employee, key, value)

        # Keep login status consistent with employment status
        user = db.query(User).filter(
            User.employee_id == employee_id
        ).first()

        if user and employee.employment_status == "Inactive":
            user.is_active = False

        db.commit()
        db.refresh(employee)

        return employee

    except Exception as error:
        db.rollback()
        print("ACTUAL UPDATE ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to update employee"
        )


# 5. DEACTIVATE EMPLOYEE - HR ONLY
@router.delete(
    "/{employee_id}"
)
def deactivate_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("HR"))
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    try:
        employee.employment_status = "Inactive"

        user = db.query(User).filter(
            User.employee_id == employee_id
        ).first()

        if user:
            user.is_active = False

        db.commit()
        db.refresh(employee)

        return {
            "message": "Employee deactivated successfully",
            "employee_id": employee.employee_id,
            "employment_status": employee.employment_status
        }

    except Exception as error:
        db.rollback()
        print("ACTUAL DELETE ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to deactivate employee"
        )

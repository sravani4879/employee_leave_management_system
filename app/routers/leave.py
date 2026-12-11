
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db

from app.models.employee import Employee
from app.models.user import User
from app.models.leave import LeaveRequest, LeaveBalance

from app.schemas.leave import (
    LeaveApply,
    LeaveResponse,
    LeaveReview,
    LeaveBalanceResponse
)

from app.services.auth_dependencies import get_current_user


router = APIRouter(
    prefix="/leaves",
    tags=["Leave Management"]
)


# Helper: Calculate pending leave days
def get_pending_days(
    db: Session,
    employee_id: int,
    leave_type: str,
    exclude_leave_id: int | None = None
) -> int:

    query = db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == employee_id,
        LeaveRequest.leave_type == leave_type,
        LeaveRequest.status == "Pending"
    )

    if exclude_leave_id is not None:
        query = query.filter(
            LeaveRequest.leave_id != exclude_leave_id
        )

    pending_requests = query.all()

    return sum(
        request.total_days for request in pending_requests
    )


# Helper: Prepare leave balance response
def build_balance_response(
    db: Session,
    balance: LeaveBalance
):

    pending_days = get_pending_days(
        db=db,
        employee_id=balance.employee_id,
        leave_type=balance.leave_type
    )

    return {
        "employee_id": balance.employee_id,
        "leave_type": balance.leave_type,
        "total_balance": balance.total_balance,
        "used_days": balance.used_days,
        "remaining_days": (
            balance.total_balance
            - balance.used_days
            - pending_days
        )
    }


# 1. Employee - Apply for Leave
@router.post(
    "/apply",
    response_model=LeaveResponse,
    status_code=status.HTTP_201_CREATED
)
def apply_leave(
    leave_data: LeaveApply,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:
        # Lock employee row to serialize leave applications
        employee = db.query(Employee).filter(
            Employee.employee_id == current_user.employee_id
        ).with_for_update().first()

        if employee is None or employee.employment_status != "Active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only active employees can apply for leave"
            )

        if leave_data.start_date < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Leave start date cannot be in the past"
            )

        total_days = (
            leave_data.end_date - leave_data.start_date
        ).days + 1

        # Lock the employee's leave balance row
        balance = db.query(LeaveBalance).filter(
            LeaveBalance.employee_id == current_user.employee_id,
            LeaveBalance.leave_type == leave_data.leave_type
        ).with_for_update().first()

        if balance is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Leave balance not found for this leave type"
            )

        # Check overlapping pending or approved requests
        overlapping_leave = db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == current_user.employee_id,
            LeaveRequest.status.in_(["Pending", "Approved"]),
            LeaveRequest.start_date <= leave_data.end_date,
            LeaveRequest.end_date >= leave_data.start_date
        ).first()

        if overlapping_leave:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have a pending or approved leave for these dates"
            )

        pending_days = get_pending_days(
            db=db,
            employee_id=current_user.employee_id,
            leave_type=leave_data.leave_type
        )

        available_days = (
            balance.total_balance
            - balance.used_days
            - pending_days
        )

        if total_days > available_days:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Insufficient leave balance. "
                    f"Available days: {available_days}"
                )
            )

        new_leave = LeaveRequest(
            employee_id=current_user.employee_id,
            leave_type=leave_data.leave_type,
            start_date=leave_data.start_date,
            end_date=leave_data.end_date,
            total_days=total_days,
            reason=leave_data.reason,
            status="Pending"
        )

        db.add(new_leave)
        db.commit()
        db.refresh(new_leave)

        return new_leave

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to submit leave request"
        )


# 2. Employee - View Own Leave Requests
@router.get(
    "/my",
    response_model=list[LeaveResponse]
)
def get_my_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == current_user.employee_id
    ).order_by(
        LeaveRequest.created_at.desc()
    ).all()


# 3. Manager - View Team Leave Requests
@router.get(
    "/team",
    response_model=list[LeaveResponse]
)
def get_team_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "Manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can view team leave requests"
        )

    return db.query(LeaveRequest).join(
        Employee,
        LeaveRequest.employee_id == Employee.employee_id
    ).filter(
        Employee.manager_id == current_user.employee_id
    ).order_by(
        LeaveRequest.created_at.desc()
    ).all()


# 4. Manager - Approve or Reject Leave
@router.put(
    "/{leave_id}/review",
    response_model=LeaveResponse
)
def review_leave(
    leave_id: int,
    review_data: LeaveReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "Manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can review leave requests"
        )

    try:
        # Lock leave request to prevent simultaneous reviews
        leave = db.query(LeaveRequest).filter(
            LeaveRequest.leave_id == leave_id
        ).with_for_update().first()

        if leave is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leave request not found"
            )

        # Lock employee row to coordinate with leave applications
        employee = db.query(Employee).filter(
            Employee.employee_id == leave.employee_id
        ).with_for_update().first()

        if (
            employee is None
            or employee.manager_id != current_user.employee_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can review only your team members' leave requests"
            )

        if leave.status != "Pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This leave request has already been reviewed"
            )

        if review_data.status == "Approved":

            balance = db.query(LeaveBalance).filter(
                LeaveBalance.employee_id == leave.employee_id,
                LeaveBalance.leave_type == leave.leave_type
            ).with_for_update().first()

            if balance is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Leave balance not found"
                )

            # Exclude the current request from pending reservations
            other_pending_days = get_pending_days(
                db=db,
                employee_id=leave.employee_id,
                leave_type=leave.leave_type,
                exclude_leave_id=leave.leave_id
            )

            available_days = (
                balance.total_balance
                - balance.used_days
                - other_pending_days
            )

            if leave.total_days > available_days:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Insufficient leave balance"
                )

            balance.used_days += leave.total_days

        leave.status = review_data.status
        leave.reviewed_by = current_user.employee_id
        leave.reviewed_at = datetime.now()

        db.commit()
        db.refresh(leave)

        return leave

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to review leave request"
        )


# 5. HR - View All Leave Requests
@router.get(
    "/hr/all",
    response_model=list[LeaveResponse]
)
def get_all_leave_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "HR":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR can view all leave requests"
        )

    return db.query(LeaveRequest).order_by(
        LeaveRequest.created_at.desc()
    ).all()


# 6. HR - View All Employees' Leave Balances
@router.get(
    "/hr/balances",
    response_model=list[LeaveBalanceResponse]
)
def get_all_leave_balances(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "HR":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR can view all leave balances"
        )

    balances = db.query(LeaveBalance).all()

    return [
        build_balance_response(db, balance)
        for balance in balances
    ]


# 7. Employee - View Own Leave Balance
@router.get(
    "/balance/my",
    response_model=list[LeaveBalanceResponse]
)
def get_my_leave_balance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    balances = db.query(LeaveBalance).filter(
        LeaveBalance.employee_id == current_user.employee_id
    ).all()

    return [
        build_balance_response(db, balance)
        for balance in balances
    ]

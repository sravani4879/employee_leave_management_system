
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from app.models.user import User
from app.schemas.auth import UserLogin, TokenResponse
from app.services.security import verify_password, create_access_token
from app.services.auth_dependencies import get_current_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


# Login API
@router.post("/login", response_model=TokenResponse)
def login(login_data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.employee_id == login_data.employee_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid employee ID or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid employee ID or password"
        )

    access_token = create_access_token(
        data={
            "sub": str(user.user_id),
            "employee_id": user.employee_id,
            "role": user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# Protected API - Get current user
@router.get("/me")
def get_my_account(current_user: User = Depends(get_current_user)):

    return {
        "user_id": current_user.user_id,
        "employee_id": current_user.employee_id,
        "role": current_user.role,
        "is_active": current_user.is_active
    }

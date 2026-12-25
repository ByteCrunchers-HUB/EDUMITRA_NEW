from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, get_current_user
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.db.session import get_db
from app.models import (
    Department,
    Faculty,
    Institution,
    Program,
    RefreshToken,
    Regulation,
    Role,
    Student,
    User,
    UserRole,
)
from app.schemas.common import ForgotPasswordRequest, LoginRequest, RefreshRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)) -> dict:
    stmt = (
        select(User)
        .options(selectinload(User.roles).selectinload(UserRole.role))
        .where(User.email == body.email.lower())
    )
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user or not verify_password(body.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")

    roles = [ur.role.name for ur in user.roles if ur.role]
    access_token = create_access_token(str(user.id), roles, str(user.institution_id))
    raw_refresh, family_id, expires_at = create_refresh_token(str(user.id))
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            family_id=family_id,
            expires_at=expires_at,
        )
    )
    return {
        "access_token": access_token,
        "refresh_token": raw_refresh,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "roles": roles,
            "primary_role": roles[0] if roles else "student",
        },
    }


@router.post("/register", status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)) -> dict:
    existing = (await db.execute(select(User).where(User.email == body.email.lower()))).scalar_one_or_none()
    if existing:
        raise ConflictError("An account with this email already exists")

    inst = (await db.execute(select(Institution).where(Institution.code == "AU"))).scalar_one()
    role = (await db.execute(select(Role).where(Role.name == body.role))).scalar_one()
    dept = (await db.execute(select(Department).where(Department.code == "CSE"))).scalar_one()

    user = User(
        institution_id=inst.id,
        email=body.email.lower(),
        full_name=body.full_name.strip(),
        password_hash=hash_password(body.password),
    )
    db.add(user)
    await db.flush()
    db.add(UserRole(user_id=user.id, role_id=role.id, department_id=dept.id))

    if body.role == "student":
        prog = (await db.execute(select(Program).where(Program.code == "BTECH-CSE"))).scalar_one()
        reg = (await db.execute(select(Regulation).where(Regulation.code == "R24"))).scalar_one()
        db.add(
            Student(
                user_id=user.id,
                program_id=prog.id,
                regulation_id=reg.id,
                roll_number=body.roll_or_emp_code.upper(),
                batch_year=2024,
                current_semester=3,
            )
        )
    else:
        db.add(
            Faculty(
                user_id=user.id,
                department_id=dept.id,
                employee_code=body.roll_or_emp_code.upper(),
            )
        )

    access_token = create_access_token(str(user.id), [body.role], str(inst.id))
    raw_refresh, family_id, expires_at = create_refresh_token(str(user.id))
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            family_id=family_id,
            expires_at=expires_at,
        )
    )
    return {
        "access_token": access_token,
        "refresh_token": raw_refresh,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "roles": [body.role],
            "primary_role": body.role,
        },
    }


@router.post("/refresh")
async def refresh_tokens(body: RefreshRequest, db: AsyncSession = Depends(get_db)) -> dict:
    try:
        payload = decode_token(body.refresh_token)
    except Exception:
        raise UnauthorizedError("Invalid refresh token")
    if payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid token type")

    token_h = hash_token(body.refresh_token)
    stored = (await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_h))).scalar_one_or_none()
    if not stored or stored.revoked_at is not None:
        raise UnauthorizedError("Refresh token revoked or unknown")

    stored.revoked_at = datetime.now(timezone.utc)
    user = (
        await db.execute(
            select(User).options(selectinload(User.roles).selectinload(UserRole.role)).where(User.id == stored.user_id)
        )
    ).scalar_one()
    roles = [ur.role.name for ur in user.roles if ur.role]
    access_token = create_access_token(str(user.id), roles, str(user.institution_id))
    new_refresh, fam, exp = create_refresh_token(str(user.id), family_id=stored.family_id)
    db.add(RefreshToken(user_id=user.id, token_hash=hash_token(new_refresh), family_id=fam, expires_at=exp))
    return {"access_token": access_token, "refresh_token": new_refresh}


@router.get("/me")
async def get_me(current: CurrentUser = Depends(get_current_user)) -> dict:
    return {
        "id": str(current.id),
        "email": current.email,
        "full_name": current.full_name,
        "roles": current.roles,
        "primary_role": current.roles[0] if current.roles else "student",
    }


@router.post("/forgot-password")
async def forgot_password(body: ForgotPasswordRequest) -> dict:
    return {
        "message": f"If an account exists for {body.email}, password reset instructions have been queued."
    }

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from .db import get_session
from .models import TenantModel, UserModel
from .schemas import RegisterIn, UserOut, Token
from .security import create_access_token, hash_password, verify_password

router  =APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterIn, session: AsyncSession = Depends(get_session)):
    tenant = TenantModel(name=payload.company_name)
    session.add(tenant)
    await session.flush() # Assigns tenant.id without committing

    user = UserModel(
        tenant_id = tenant.id,
        email = payload.email.lower(),
        password_hash = hash_password(payload.password),
        role = "owner",
    )
    session.add(user)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    
    await session.refresh(user)
    return user

@router.post("/login", response_model=Token)
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: AsyncSession = Depends(get_session)
):
    user = await session.scalar(
        select(UserModel).where(UserModel.email == form.username.lower())
        )

    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail= "Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return Token(access_token=create_access_token(user.id, user.tenant_id))
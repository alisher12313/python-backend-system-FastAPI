from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Body, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import RefreshTokenBearer, AccessTokenBearer
from src.modules.auth.schema import UserRegisterResponse, UserRegisterModel, UserLoginModel
from src.modules.auth.service import AuthService

router = APIRouter()
auth_service = AuthService()

@router.post("/register", response_model=UserRegisterResponse, status_code=HTTPStatus.CREATED)
async def register_user(
        user_data: Annotated[UserRegisterModel, Body()],
        session: Annotated[AsyncSession, Depends(get_session)]
):
    return await auth_service.register_user(user_data, session)

@router.post(
    "/login",
    status_code=HTTPStatus.OK,
)
async def login_user(
    login_data: Annotated[UserLoginModel, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await auth_service.login_user(login_data, session)

@router.post("/refresh")
async def refresh_access_token(
    token_data: Annotated[dict, Depends(RefreshTokenBearer())],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await auth_service.refresh_token(token_data, session)


@router.post("/logout")
async def logout_user(
    token_data: Annotated[dict, Depends(AccessTokenBearer())],
):
    return await auth_service.revoke_token(token_data)


@router.get("/verify-email")
async def verify_email(
    token: str,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await auth_service.verify_email(token, session)
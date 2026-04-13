from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Body, Query, Path, HTTPException, status
from pydantic import EmailStr
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import get_user_id
from src.modules.users.schemas import UserPublic, UserCreate, UserWithNews, UserUpdate, UserWithNewsCountPublic
from src.modules.users.service import UserService
from src.modules.users.models import User

router = APIRouter(tags=["users"])
service = UserService()


@router.get("/lookup", response_model=UserPublic, status_code=HTTPStatus.OK)
async def search_for_user(
    session: Annotated[AsyncSession, Depends(get_session)],
    username: Annotated[str | None, Query()] = None,
    email: Annotated[EmailStr | None, Query()] = None,
    mode: Annotated[str, Query()] = "and",
):
    return await service.search(session=session, username=username, email=email, mode=mode)


@router.get("/lookup/profile", response_model=UserWithNews, status_code=HTTPStatus.OK)
async def lookup_user_profile(
    session: Annotated[AsyncSession, Depends(get_session)],
    username: Annotated[str | None, Query()] = None,
    email: Annotated[EmailStr | None, Query()] = None,
    mode: Annotated[str, Query()] = "and",
):
    return await service.search_profile(
        session=session,
        username=username,
        email=email,
        mode=mode,
    )


@router.get("", response_model=list[UserWithNewsCountPublic], status_code=HTTPStatus.OK)
async def list_users(
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await service.find_all(session=session, limit=limit, offset=offset)


@router.get("/{user_id}/profile", response_model=UserWithNews, status_code=HTTPStatus.OK)
async def get_user_profile(
    user_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await service.get_profile_by_id(user_id, session)


@router.get("/{user_id}", response_model=UserPublic, status_code=HTTPStatus.OK)
async def get_user(
    user_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await service.get_entity_by_id(user_id, session)


@router.post("/", response_model=UserWithNews, status_code=HTTPStatus.CREATED)
async def register_user(
    payload: Annotated[UserCreate, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    user = await service.create_user(session, payload)
    return {
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        },
        "news": [],
    }


@router.patch("/{user_id}", response_model=UserPublic, status_code=HTTPStatus.OK)
async def update_user(
    user_id: Annotated[UUID, Path()],
    payload: Annotated[UserUpdate, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    return await service.update_user(
        user_id=user_id,
        update=payload,
        session=session,
    )


@router.delete("/{user_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_user(
    user_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete users",
        )

    await service.delete_user(user_id=user_id, session=session)
    return None
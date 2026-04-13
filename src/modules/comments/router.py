from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Body, Path
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import get_user_id
from src.modules.comments.service import CommentService
from src.modules.comments.schemas import CommentCreate, CommentUpdate, CommentResponse
from src.modules.users.models import User

router = APIRouter(tags=["comments"])
service = CommentService()


@router.post("/news/{news_id}", response_model=CommentResponse, status_code=HTTPStatus.CREATED)
async def create_comment(
    news_id: Annotated[UUID, Path()],
    payload: Annotated[CommentCreate, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    return await service.create_comment(
        session=session,
        news_id=news_id,
        user_id=current_user.id,
        payload=payload,
    )


@router.get("/news/{news_id}", response_model=list[CommentResponse], status_code=HTTPStatus.OK)
async def list_comments_for_news(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await service.list_comments_for_news(
        session=session,
        news_id=news_id,
    )


@router.patch("/{comment_id}", response_model=CommentResponse, status_code=HTTPStatus.OK)
async def update_comment(
    comment_id: Annotated[UUID, Path()],
    payload: Annotated[CommentUpdate, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    return await service.update_comment(
        session=session,
        comment_id=comment_id,
        user_id=current_user.id,
        payload=payload,
    )


@router.delete("/{comment_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_comment(
    comment_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    await service.delete_comment(
        session=session,
        comment_id=comment_id,
        user_id=current_user.id,
    )
    return None
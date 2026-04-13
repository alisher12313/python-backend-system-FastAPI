from http import HTTPStatus
from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Body
from fastapi.params import Depends, Query, Path
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import get_user_id
from src.modules.news.schemas import (
    CreateNewsModel,
    NewsPublic,
    UpdateNewsModel,
    NewsCardPublic,
    PublishToggleResponse,
)
from src.modules.news.service import NewsService
from src.modules.users.models import User

router = APIRouter(tags=["news"])
service = NewsService()


@router.get("/", response_model=list[NewsCardPublic])
async def list_news(
    session: Annotated[AsyncSession, Depends(get_session)],
    status: Annotated[Optional[str], Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await service.get_news(
        session=session,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.get("/profile-news", response_model=list[NewsCardPublic])
async def see_my_posts(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
    status: Annotated[Optional[str], Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await service.get_news(
        session=session,
        id=current_user.id,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.post("/", response_model=NewsPublic, status_code=HTTPStatus.CREATED)
async def create_news(
    model: Annotated[CreateNewsModel, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    news, tags = await service.create_news(
        create_model=model,
        session=session,
        author_id=current_user.id,
    )

    return {
        "title": news.title,
        "content": news.content,
        "status": news.status.value,
        "comments": [],
        "tags": [{"id": t.id, "name": t.name} for t in tags],
        "likes_count": 0,
        "dislikes_count": 0,
    }


@router.post("/{news_id}/publish", response_model=PublishToggleResponse)
async def publish_news(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    return await service.toggle_publish(
        news_id=news_id,
        current_user=current_user,
        session=session,
    )


@router.post("/{news_id}/unpublish", response_model=PublishToggleResponse)
async def unpublish_news(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    return await service.toggle_publish(
        news_id=news_id,
        current_user=current_user,
        session=session,
    )


@router.patch("/{news_id}", response_model=NewsPublic)
async def update_news(
    news_id: Annotated[UUID, Path()],
    model: Annotated[UpdateNewsModel, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    await service.update_news(
        news_id=news_id,
        current_user=current_user,
        update=model,
        session=session,
    )

    return await service.get_news_by_id(
        news_id,
        session,
        id=current_user.id,
    )


@router.delete("/{news_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_news(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    await service.delete_news(
        news_id=news_id,
        current_user=current_user,
        session=session,
    )
    return None


@router.get("/profile/{news_id}", response_model=NewsPublic)
async def get_news_by_user_id(
    news_id: Annotated[UUID, Path()],
    current_user: Annotated[User, Depends(get_user_id)],
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await service.get_news_by_id(
        news_id,
        session,
        id=current_user.id,
        limit=limit,
        offset=offset,
    )


@router.get("/{news_id}", response_model=NewsPublic)
async def get_news_by_id_no_user_id(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await service.get_news_by_id(
        news_id,
        session,
        limit=limit,
        offset=offset,
    )

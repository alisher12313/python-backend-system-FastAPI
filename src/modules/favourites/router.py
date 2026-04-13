from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import get_user_id
from src.modules.users.models import User
from src.modules.favourites.service import FavouriteService

router = APIRouter(tags=["favourites"])
service = FavouriteService()


@router.post("/news/{news_id}", status_code=HTTPStatus.CREATED)
async def add_to_favourites(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    favourite = await service.add_to_favourites(
        session=session,
        news_id=news_id,
        user_id=current_user.id,
    )
    return {
        "id": favourite.id,
        "news_id": favourite.news_id,
        "user_id": favourite.user_id,
        "message": "Added to favourites",
    }


@router.delete("/news/{news_id}", status_code=HTTPStatus.NO_CONTENT)
async def remove_from_favourites(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    await service.remove_from_favourites(
        session=session,
        news_id=news_id,
        user_id=current_user.id,
    )
    return None


@router.get("/", status_code=HTTPStatus.OK)
async def list_my_favourites(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    favourites = await service.list_my_favourites(
        session=session,
        user_id=current_user.id,
    )

    return [
        {
            "id": fav.id,
            "news_id": fav.news_id,
            "title": fav.news.title if fav.news else None,
        }
        for fav in favourites
    ]
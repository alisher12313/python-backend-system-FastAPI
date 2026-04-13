from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Body, Path
from pydantic import BaseModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import AccessTokenBearer
from src.modules.reactions.service import ReactionService
from src.modules.reactions.models import ReactionType


router = APIRouter(tags=["reactions"])
service = ReactionService()
access_token_bearer = AccessTokenBearer()

class ReactRequest(BaseModel):
    type: ReactionType


@router.post("/news/{news_id}", status_code=HTTPStatus.OK)
async def react_to_news(
    news_id: Annotated[UUID, Path()],
    payload: Annotated[ReactRequest, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    user_data = Depends(access_token_bearer),
):
    r = await service.react_to_news(session=session, news_id=news_id, user_id=user_data['sub'], reaction_type=payload.type)
    return {"news_id": r.news_id, "user_id": r.user_id, "type": r.type.value}


@router.delete("/news/{news_id}", status_code=HTTPStatus.NO_CONTENT)
async def remove_reaction(
    news_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    user_id = Depends(access_token_bearer),
):
    await service.remove_reaction(session=session, news_id=news_id, user_id=user_id['sub'])
    return None
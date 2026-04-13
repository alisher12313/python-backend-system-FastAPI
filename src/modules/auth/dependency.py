from http import HTTPStatus
from typing import Annotated

from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.requests import Request

from src.db.main import get_session
from src.db.redis import token_in_blocklist
from src.modules.auth.utils import decode_token
from src.modules.users.models import User
from src.modules.users.service import UserService

service = UserService()

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        credentials =  await super().__call__(request=request)

        token = credentials.credentials
        token_data = decode_token(token)

        if not self.token_valid(token):
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail="Invalid or expired token")

        if await token_in_blocklist(token_data["jti"]):
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail={
                "error": "This token is invalid or has been revoked",
                "resolution": "Please get new token"
                }
            )

        self.verify_token_data(token_data)

        return token_data

    def token_valid(self, token: str) -> bool:
        token_data = decode_token(token)

        if token_data is not None:
            return True

        return False

    def verify_token_data(self, token_data: dict) -> None:
        raise NotImplementedError("Please override this method in child classes")

class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data['refresh']:
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail="Should be access token")

class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data['refresh']:
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail="Should be refresh token")

async def get_user_id(token_data: dict = Depends(AccessTokenBearer()), session: AsyncSession = Depends(get_session)):
    user_id = token_data['sub']

    user = await service.get_entity_by_id(user_id, session)

    return user

class RoleChecker:
    def __init__(self, roles: list[str]) -> None:
        self.roles = roles

    def __call__(
        self,
        current_user: Annotated[User, Depends(get_user_id)],
    ) -> User:
        if current_user.role in self.roles:
            return current_user

        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail="Operation not permitted",
        )


from datetime import datetime
from http import HTTPStatus
from typing import Optional

from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.redis import add_token_blacklist
from src.modules.auth.schema import UserRegisterModel, UserLoginModel
from src.modules.users.models import User
from src.modules.users.service import UserService
from src.modules.auth.utils import generate_password_hash, verify_password, create_access_token, decode_token, \
    create_email_verification_token
from src.tasks import send_verification_email_task, send_password_reset_email_task

user_service = UserService()

class AuthService:

    async def register_user(self, user_data: UserRegisterModel, session: AsyncSession):
        schema_dict = user_data.model_dump()

        username = schema_dict['username']
        user_email = schema_dict['email']
        password = schema_dict.pop('password')
        schema_dict['role'] = "user"

        username_exists = await user_service.find_by_username(username, session)
        email_exists = await user_service.find_by_email(user_email, session)

        if username_exists or email_exists:
            raise HTTPException(status_code=HTTPStatus.CONFLICT, detail="User with this email or username already exists")

        hashed_password = generate_password_hash(password)

        user = User(
            **schema_dict,
            password_hash=hashed_password
        )

        session.add(user)

        await session.commit()
        await session.refresh(user)

        verification_token = create_email_verification_token(str(user.id))
        send_verification_email_task.delay(user.email, verification_token)

        return user

    async def login_user(self, login_data: UserLoginModel, session: AsyncSession):
        user = await user_service.find_by_email(login_data.email, session)

        if user is None:
            raise HTTPException(
                status_code=HTTPStatus.UNAUTHORIZED,
                detail="Invalid email or password"
            )

        password_valid = verify_password(login_data.password, user.password_hash)

        if not password_valid:
            raise HTTPException(
                status_code=HTTPStatus.UNAUTHORIZED,
                detail="Invalid email or password"
            )

        access_token = create_access_token(
            user_data={
                "user_id": str(user.id),
                "user_email": str(user.email),
                "user_role": str(user.role)
            }
        )

        refresh_token = create_access_token(
            user_data={
                'email': str(user.email),
                'user_id': str(user.id),
            },
            refresh=True
        )

        return {
            "message": "login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "email": str(user.email),
                "user_id": str(user.id),
                "role": str(user.role),
            }
        }

    async def refresh_token(self, token: dict, session: AsyncSession):
        user_id = token["sub"]

        user: User | None = await user_service.get_entity_by_id(user_id, session)

        if user is None:
            raise HTTPException(
                status_code=HTTPStatus.UNAUTHORIZED,
                detail="User not found"
            )

        new_token = create_access_token(
            user_data={
                "user_id": str(user.id),
                "user_email": str(user.email),
                "user_role": str(user.role)
            },
            refresh=False
        )

        return {
            "access_token": new_token,
            "token_type": "Bearer"
        }

    async def revoke_token(self, token: dict):
        jti = token['jti']

        await add_token_blacklist(jti)

        return {
            "message": "logged out successfully"
        }

    async def verify_email(self, token: str, session: AsyncSession):
        try:
            payload = decode_token(token)
        except Exception:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail="Invalid or expired token"
            )

        user_id = payload.get("sub")

        user = await user_service.get_entity_by_id(user_id, session)

        if not user:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND,
                detail="User not found"
            )

        user.is_verified = True

        session.add(user)
        await session.commit()

        return {"message": "Email verified successfully"}
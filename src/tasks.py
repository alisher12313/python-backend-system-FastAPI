import asyncio

from src.celery_app import celery_app
from fastapi_mail import FastMail, MessageSchema, MessageType

from src.config import Settings
from src.mail_conf import mail_conf


@celery_app.task(name="src.tasks.send_verification_email")
def send_verification_email_task(email: str, token: str) -> None:
    verify_link = f"{Settings.FRONTEND_URL}/verify-email?token={token}"

    html = f"""
    <h3>Email confirmation</h3>
    <p>Click the link below to verify your email:</p>
    <a href="{verify_link}">{verify_link}</a>
    """

    message = MessageSchema(
        subject="Confirm your email",
        recipients=[email],
        body=html,
        subtype=MessageType.html,
    )

    asyncio.run(FastMail(mail_conf).send_message(message))


@celery_app.task(name="src.tasks.send_password_reset_email")
def send_password_reset_email_task(email: str, token: str) -> None:
    reset_link = f"{Settings.FRONTEND_URL}/reset-password?token={token}"

    html = f"""
    <h3>Password reset</h3>
    <p>Click the link below to reset your password:</p>
    <a href="{reset_link}">{reset_link}</a>
    """

    message = MessageSchema(
        subject="Reset your password",
        recipients=[email],
        body=html,
        subtype=MessageType.html,
    )

    asyncio.run(FastMail(mail_conf).send_message(message))
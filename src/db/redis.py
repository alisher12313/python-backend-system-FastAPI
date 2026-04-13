import redis.asyncio as redis
from src.config import Settings

JTI_EXPIRY = 3600
REDIS_HOST = Settings.REDIS_HOST
REDIS_PORT = Settings.REDIS_PORT
token_blocklist = redis.StrictRedis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=0
)

async def add_token_blacklist(jti: str) -> None:
    await token_blocklist.set(
        name=jti,
        value="",
        ex=JTI_EXPIRY
    )

async def token_in_blocklist(jti: str) -> bool:
    name = await token_blocklist.get(name=jti)

    return name is not None
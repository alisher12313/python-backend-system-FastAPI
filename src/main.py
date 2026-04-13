from fastapi import FastAPI

from src.modules.users.routes import router as user_router
from src.modules.news.router import router as news_router
from src.modules.comments.router import router as comments_router
from src.modules.reactions.router import router as reaction_router
from src.modules.tags.router import router as tags_router
from src.modules.auth.router import router as auth_router
from src.modules.favourites.router import router as fav_router
from src.middleware import register_middlewares

version = "v1"
app = FastAPI(version=version)

register_middlewares(app,
    allowed_origins=[
        "http://localhost",
        "http://127.0.0.1",
    ],
    allowed_hosts=[
        "localhost",
        "127.0.0.1",
    ],)

app.include_router(user_router, prefix=f"/api/{version}/users")
app.include_router(news_router, prefix=f"/api/{version}/news")
app.include_router(comments_router, prefix=f"/api/{version}/comments")
app.include_router(reaction_router, prefix=f"/api/{version}/reactions")
app.include_router(tags_router, prefix=f"/api/{version}/tags")
app.include_router(auth_router, prefix=f"/api/{version}/auth")
app.include_router(fav_router, prefix=f"/api/{version}/favourites")
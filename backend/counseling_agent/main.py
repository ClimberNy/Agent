"""
FastAPI 应用工厂
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

from counseling_agent.api.routes import auth, chat, admin
from counseling_agent.db.session import engine, Base
from counseling_agent.models.database import User, ChatRecord, Admin  # noqa: F401 — 确保表注册
from counseling_agent.models.context import UserContextDB, VisitRecordDB  # noqa: F401


def create_app() -> FastAPI:
    app = FastAPI(title="心理咨询 Agent API", version="2.0.0")

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(auth.router, prefix="/api")
    app.include_router(chat.router, prefix="/api")
    app.include_router(admin.router, prefix="/api/admin")

    # 全局异常处理
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.exception("未处理的异常")
        return JSONResponse(status_code=500, content={"code": 500, "message": "服务器内部错误"})

    # 启动时创建表
    Base.metadata.create_all(bind=engine)

    return app


app = create_app()

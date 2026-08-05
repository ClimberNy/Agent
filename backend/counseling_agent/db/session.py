"""
统一数据库会话管理
合并原 psych_agent.db + counseling_agent.db 为单一 data/app.db
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from counseling_agent.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},  # SQLite 必须
    echo=settings.db_echo,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI 依赖注入：获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

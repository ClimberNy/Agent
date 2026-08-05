"""
统一配置管理 — 使用 pydantic-settings 从 .env 加载
"""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # ===================== JWT =====================
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # ===================== 路径 =====================
    embedding_model_path: str = "models/bge-large-zh"
    personality_db_path: str = "data/vectordb/personality"
    suicide_risk_db_path: str = "data/vectordb/suicide_risk"
    counseling_db_path: str = "data/vectordb/counseling"
    chat_history_db_path: str = "data/vectordb/chat_history"

    # ===================== LLM =====================
    llm_model: str = "qwen-turbo"
    llm_api_key: str = ""
    llm_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_temperature: float = 0.55
    llm_max_tokens: int = 2048

    # ===================== 数据库 =====================
    database_url: str = "sqlite:///./data/app.db"
    db_echo: bool = False

    # ===================== Agent 参数 =====================
    sliding_window_size: int = 3
    personality_decide_threshold: int = 3
    device: str = "auto"
    emergency_hotline: str = "全国心理危机干预热线：400-161-9995 或 010-82951332"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局单例
settings = Settings()

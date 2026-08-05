"""
ChromaDB 客户端工厂
"""
import os
import chromadb
from chromadb.config import Settings


def create_chroma_client(db_path: str) -> chromadb.PersistentClient:
    """创建 ChromaDB 持久化客户端"""
    os.makedirs(db_path, exist_ok=True)
    return chromadb.PersistentClient(
        path=db_path,
        settings=Settings(allow_reset=True, anonymized_telemetry=False),
    )

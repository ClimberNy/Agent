"""
用户上下文持久化管理器
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)

from counseling_agent.db.session import SessionLocal
from counseling_agent.models.context import (
    UserContextDB, VisitRecordDB, AgentContext, VisitRecord,
)


class DBContextManager:
    """用户上下文管理器：内存缓存 + 数据库持久化"""

    def __init__(self):
        self._cache: Dict[str, AgentContext] = {}

    def _get_session(self) -> Session:
        return SessionLocal()

    def load_context(self, user_id: str) -> AgentContext:
        """加载用户上下文（缓存 → DB → 新建）"""
        if user_id in self._cache:
            return self._cache[user_id]

        session = self._get_session()
        try:
            db_context = session.query(UserContextDB).filter(UserContextDB.id == user_id).first()
            if db_context:
                db_visits = (
                    session.query(VisitRecordDB)
                    .filter(VisitRecordDB.user_id == user_id)
                    .order_by(VisitRecordDB.visit_time.desc())
                    .all()
                )
                context = AgentContext.from_db_model(db_context, db_visits)
                self._cache[user_id] = context
                logger.info("从数据库加载用户上下文 user_id=%s visit_count=%s", user_id, len(context.visit_records))
                return context
        except SQLAlchemyError as e:
            logger.warning("从数据库加载用户上下文失败，将创建新上下文 user_id=%s error=%s", user_id, e)
        finally:
            session.close()

        context = AgentContext(user_id)
        self._cache[user_id] = context
        return context

    def save_context(self, context: AgentContext) -> None:
        """保存上下文到数据库"""
        session = self._get_session()
        try:
            db_context = session.query(UserContextDB).filter(UserContextDB.id == context.user_id).first()
            if not db_context:
                db_context = context.to_db_model()
                session.add(db_context)
            else:
                db_context.long_term_summary = context.long_term_summary
                db_context.last_update_time = context.last_update_time
                db_context.current_visit_id = context.current_visit_id

            # 增量更新来访记录：先删后加
            session.query(VisitRecordDB).filter(VisitRecordDB.user_id == context.user_id).delete()
            for visit in context.visit_records:
                session.add(visit.to_db_model())

            session.commit()
            self._cache[context.user_id] = context
            logger.info("成功保存用户上下文 user_id=%s", context.user_id)
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("保存用户上下文失败 user_id=%s error=%s", context.user_id, e)
        finally:
            session.close()

    def delete_context(self, user_id: str) -> None:
        """删除用户上下文（内存 + 数据库）"""
        self._cache.pop(user_id, None)

        session = self._get_session()
        try:
            session.query(VisitRecordDB).filter(VisitRecordDB.user_id == user_id).delete()
            session.query(UserContextDB).filter(UserContextDB.id == user_id).delete()
            session.commit()
            logger.info("已清空用户数据库记录 user_id=%s", user_id)
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("清空用户上下文失败 user_id=%s error=%s", user_id, e)
        finally:
            session.close()

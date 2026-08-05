"""
管理员路由：登录、用户管理
"""
import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from jose import jwt
import logging

logger = logging.getLogger(__name__)

from counseling_agent.config import settings
from counseling_agent.api.deps import get_current_admin, get_db
from counseling_agent.core.agent import agent
from counseling_agent.db.session import get_db as _get_db
from counseling_agent.models.database import User, ChatRecord, Admin
from counseling_agent.models.schemas import AdminLoginRequest, AdminToken, UserQueryRequest

router = APIRouter(tags=["管理员"])


def _create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


@router.post("/login", response_model=AdminToken)
def admin_login(req: AdminLoginRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == req.username).first()
    if not admin or not admin.verify_password(req.password):
        raise HTTPException(status_code=401, detail="管理员用户名或密码错误")
    access_token = _create_access_token(
        data={"sub": admin.id},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": admin.username,
        "admin_id": admin.id,
    }


@router.get("/users")
def get_all_users(current_admin: Admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.create_time.desc()).all()
    user_list = [
        {
            "user_id": u.id,
            "nickname": u.nickname,
            "create_time": u.create_time,
            "chat_count": len(u.chat_records),
        }
        for u in users
    ]
    return {"code": 200, "data": user_list}


@router.post("/user/chat")
def get_user_chat_history(
    query: UserQueryRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if not query.user_id and not query.nickname:
        raise HTTPException(status_code=400, detail="必须提供 user_id 或 nickname")

    if query.user_id:
        user = db.query(User).filter(User.id == query.user_id).first()
    else:
        user = db.query(User).filter(User.nickname == query.nickname).first()

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    records = (
        db.query(ChatRecord)
        .filter(ChatRecord.user_id == user.id)
        .order_by(ChatRecord.create_time.asc())
        .all()
    )

    chat_history = [
        {
            "record_id": r.id,
            "user_input": r.user_input,
            "bot_response": r.bot_response,
            "create_time": r.create_time,
        }
        for r in records
    ]

    return {"code": 200, "user_info": {"user_id": user.id, "nickname": user.nickname}, "chat_history": chat_history}


@router.delete("/user/{user_id}")
def delete_user(user_id: str, current_admin: Admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"用户 ID {user_id} 不存在")

    chat_del_count = db.query(ChatRecord).filter(ChatRecord.user_id == user_id).delete()
    db.delete(user)

    # 同步删除 Agent 上下文
    try:
        agent.context_manager.delete_context(user_id)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除 Agent 数据失败，已回滚：{str(e)}")

    db.commit()
    logger.info("管理员删除用户 admin=%s deleted_user=%s chats_deleted=%s", current_admin.username, user_id, chat_del_count)

    return {
        "code": 200,
        "message": f"用户 {user_id} 及所有关联数据已删除",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "detail": {"chat_records_deleted": chat_del_count},
    }

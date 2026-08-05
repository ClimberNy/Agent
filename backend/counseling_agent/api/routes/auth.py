"""
用户认证路由：注册、登录
"""
import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from jose import jwt

from counseling_agent.config import settings
from counseling_agent.db.session import get_db
from counseling_agent.models.database import User
from counseling_agent.models.schemas import LoginRequest, RegisterRequest, Token

router = APIRouter(tags=["认证"])


def _create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.nickname == req.nickname).first():
        raise HTTPException(status_code=400, detail="昵称已存在")
    user = User(id=str(uuid.uuid4()), nickname=req.nickname)
    user.set_password(req.password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"code": 200, "message": "注册成功", "user_id": user.id}


@router.post("/login", response_model=Token)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.nickname == req.nickname).first()
    if not user or not user.verify_password(req.password):
        raise HTTPException(status_code=401, detail="昵称或密码错误")
    access_token = _create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "nickname": user.nickname,
        "user_id": user.id,
    }

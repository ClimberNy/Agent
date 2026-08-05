"""
FastAPI 依赖注入：JWT 认证 + 数据库会话
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from counseling_agent.config import settings
from counseling_agent.db.session import get_db
from counseling_agent.models.database import User, Admin

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login")
admin_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/admin/login")


def _decode_token(token: str) -> dict:
    """统一 JWT 解码"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        sub = payload.get("sub")
        if sub is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的认证凭据")
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="认证凭据无效或已过期")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = _decode_token(token)
    user = db.query(User).filter(User.id == payload["sub"]).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
    return user


def get_current_admin(token: str = Depends(admin_oauth2_scheme), db: Session = Depends(get_db)) -> Admin:
    payload = _decode_token(token)
    admin = db.query(Admin).filter(Admin.id == payload["sub"]).first()
    if admin is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="管理员不存在")
    return admin

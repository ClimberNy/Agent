"""
初始化默认管理员账号
Usage: python -m scripts.seed_admin
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import uuid
from counseling_agent.db.session import SessionLocal
from counseling_agent.models.database import Admin

DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"


def seed_admin():
    db = SessionLocal()
    existing = db.query(Admin).filter(Admin.username == DEFAULT_USERNAME).first()
    if existing:
        print(f"管理员 '{DEFAULT_USERNAME}' 已存在，跳过")
    else:
        admin = Admin(id=str(uuid.uuid4()), username=DEFAULT_USERNAME)
        admin.set_password(DEFAULT_PASSWORD)
        db.add(admin)
        db.commit()
        print(f"✅ 默认管理员创建成功：用户名={DEFAULT_USERNAME}，密码={DEFAULT_PASSWORD}")
    db.close()


if __name__ == "__main__":
    seed_admin()

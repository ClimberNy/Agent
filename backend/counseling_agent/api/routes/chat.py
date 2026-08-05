"""
聊天路由：发送消息、获取历史、结束来访
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from counseling_agent.api.deps import get_current_user, get_db
from counseling_agent.core.agent import agent
from counseling_agent.models.database import User, ChatRecord
from counseling_agent.models.schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["聊天"])


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_input = req.user_input.strip()
    if not user_input:
        raise HTTPException(status_code=400, detail="输入内容不能为空")

    try:
        bot_response = agent.generate_chat_response(user_id=current_user.id, user_input=user_input)
        chat_record = ChatRecord(
            id=str(uuid.uuid4()),
            user_id=current_user.id,
            user_input=user_input,
            bot_response=bot_response,
            create_time=datetime.now(),
        )
        db.add(chat_record)
        db.commit()
        db.refresh(chat_record)
        return ChatResponse(user_input=user_input, bot_response=bot_response, create_time=chat_record.create_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天服务异常：{str(e)[:200]}")


@router.get("/chat/history")
def get_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    records = (
        db.query(ChatRecord)
        .filter(ChatRecord.user_id == current_user.id)
        .order_by(ChatRecord.create_time.asc())
        .all()
    )
    history = [
        {"user_input": r.user_input, "bot_response": r.bot_response, "create_time": r.create_time}
        for r in records
    ]
    return {"code": 200, "data": history}


@router.post("/chat/end")
def end_chat(current_user: User = Depends(get_current_user)):
    agent.generate_chat_response(user_id=current_user.id, user_input="", end_visit=True)
    return {"code": 200, "message": "会话已结束"}

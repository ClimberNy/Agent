"""
核心 Agent 协调器 — 瘦身编排层，委托各专项服务
"""
import json
import logging

logger = logging.getLogger(__name__)

from counseling_agent.config import settings
from counseling_agent.db.context_manager import DBContextManager
from counseling_agent.services.llm import llm_service
from counseling_agent.core.emotion import emotion_service
from counseling_agent.core.personality import personality_service
from counseling_agent.core.suicide_risk import suicide_risk_service
from counseling_agent.core.summary import summary_service
from counseling_agent.core.prompt import prompt_builder
from counseling_agent.models.context import AgentContext, VisitRecord


class CounselingAgent:
    """AI 心理咨询师 — 编排各服务完成对话"""

    def __init__(self):
        self.context_manager = DBContextManager()
        logger.info("心理咨询 Agent 初始化完成")

    def generate_chat_response(self, user_id: str, user_input: str, end_visit: bool = False) -> str:
        # 1. 加载上下文
        context = self.context_manager.load_context(user_id)

        # 2. 获取或创建当前来访
        current_visit = context.get_current_visit()
        if not current_visit:
            visit_id = context.start_new_visit()
            current_visit = context.get_current_visit()
            logger.info("开启新来访 visit_id=%s", visit_id)

        history_summary = context.get_last_visit_summary()

        # 3. 提取核心信息（情绪 + 自杀风险 + 人格 + 诉求）
        if user_input.strip():
            self._extract_core_info(user_input, current_visit)

        # 4. 生成 Prompt → LLM 回复
        prompt = prompt_builder.build(user_input, context, current_visit)
        try:
            bot_response = llm_service.invoke(prompt)
        except Exception as e:
            bot_response = f"回复生成失败：{str(e)[:200]}"

        # 5. 记录对话
        current_visit.add_dialog(user_input, bot_response)

        # 6. 结束来访 → 生成摘要
        if end_visit:
            logger.info("正在生成本次来访摘要...")
            summary = summary_service.generate(current_visit, history_summary)
            current_visit.dialog_summary = summary
            context.end_current_visit()
            logger.info("来访摘要生成完成 summary=%s", summary[:100])

        # 7. 持久化
        self.context_manager.save_context(context)

        # 8. 调试日志
        logger.debug(
            "对话处理完成 user_id=%s visit_id=%s core_info=%s",
            user_id, current_visit.visit_id, json.dumps(current_visit.core_info, ensure_ascii=False),
        )

        return bot_response

    def _extract_core_info(self, user_input: str, current_visit: VisitRecord) -> None:
        """提取并更新核心信息"""
        current_visit.core_info["emotion"] = emotion_service.detect(user_input)
        current_visit.core_info["suicide_risk"] = suicide_risk_service.assess(user_input)

        # 人格判定：累计阈值轮数后触发
        if len(current_visit.raw_dialogs) >= settings.personality_decide_threshold:
            if not current_visit.core_info["big5_personality"]["dominant_trait"]:
                current_visit.core_info["big5_personality"] = personality_service.analyze(
                    current_visit.get_dialog_text()
                )
                logger.info("大五人格判定完成 trait=%s", current_visit.core_info["big5_personality"]["dominant_trait"])

        # 核心诉求/痛苦点补全
        try:
            extract_prompt = f"""基于用户输入，提取核心诉求和核心痛苦点，用列表形式输出，JSON格式：
{{"key_demands":["诉求1","诉求2"],"key_pain_points":["痛苦点1","痛苦点2"]}}
用户输入：{user_input}"""
            result = json.loads(llm_service.invoke(extract_prompt, low_temp=True))
            current_visit.core_info["key_demands"] = list(
                set(current_visit.core_info["key_demands"] + result.get("key_demands", []))
            )
            current_visit.core_info["key_pain_points"] = list(
                set(current_visit.core_info["key_pain_points"] + result.get("key_pain_points", []))
            )
        except Exception as e:
            logger.debug("核心诉求提取失败 error=%s", e)


# 全局单例
agent = CounselingAgent()

"""
来访摘要生成服务
"""
import json
from counseling_agent.services.llm import llm_service
from counseling_agent.models.context import VisitRecord


class SummaryService:
    """结束来访时生成专业咨询摘要"""

    def generate(self, visit: VisitRecord, history_summary: str) -> str:
        dialog_text = visit.get_dialog_text()
        prompt = f"""# 任务
基于用户本次来访对话+往期摘要，生成本次来访的专业咨询摘要，用于后续来访参考。

# 摘要必须包含：
1. 用户本次来访的核心诉求；
2. 主要情绪状态；
3. 自杀风险情况；
4. 人格特征；
5. 咨询过程中的关键沟通要点；
6. 后续跟进建议。

# 用户信息
往期摘要：{history_summary}
本次对话：{dialog_text}
核心信息：{json.dumps(visit.core_info, ensure_ascii=False, indent=2)}

# 输出要求
1. 摘要简洁专业，符合心理咨询记录规范；
2. 字数控制在300字以内；
3. 仅输出摘要内容，无额外说明。"""
        try:
            return llm_service.invoke(prompt, low_temp=True)
        except Exception:
            demands = ",".join(visit.core_info.get("key_demands", [])) or "暂无"
            return (
                f"用户本次来访，核心诉求：{demands}，"
                f"情绪：{visit.core_info['emotion']['label']}，"
                f"风险：{visit.core_info['suicide_risk']['level']}"
            )


summary_service = SummaryService()

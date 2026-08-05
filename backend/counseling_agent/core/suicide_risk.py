"""
自杀风险评估服务 — LLM 4 级判定
"""
import json
from json.decoder import JSONDecodeError
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

from counseling_agent.services.llm import llm_service


class SuicideRiskService:
    """4 级风险评估：无风险 / 低风险 / 中风险 / 高风险"""

    def assess(self, text: str) -> Dict[str, Any]:
        prompt = f"""# 任务
基于用户当前输入，专业判定自杀风险等级，分为4级：
1. 无风险：无任何自杀相关想法/表达；
2. 低风险：仅消极情绪，无自杀想法；
3. 中风险：有自杀想法，但无具体计划/行为；
4. 高风险：有具体自杀计划/准备行为，或已实施自伤。

# 用户信息
当前输入：{text}

# 输出要求
1. 输出风险等级、置信度（0-1）、判定依据（1-2句话，结合当前输入）；
2. 严格遵循JSON格式，无额外内容、无注释、无markdown符号；
3. level 必须输出中文：无风险/低风险/中风险/高风险，禁止输出数字1、2、3、4！
{{
    "level": "风险等级",
    "confidence": 0.xx,
    "reason": "判定依据"
}}"""
        try:
            response = llm_service.invoke(prompt, low_temp=True)
            raw = response.strip()
            if raw.startswith("```"):
                raw = raw.strip("```").strip("json").strip()
            result = json.loads(raw)
            result["confidence"] = max(0, min(1, float(result.get("confidence", 0.5))))
            logger.debug("自杀风险判定完成 level=%s confidence=%s", result.get("level"), result.get("confidence"))
            return result
        except (JSONDecodeError, Exception) as e:
            logger.error("自杀风险判定失败，使用安全默认值 error=%s", e)
            return {"level": "无风险", "confidence": 0.5, "reason": "模型判定失败，默认无风险"}


suicide_risk_service = SuicideRiskService()

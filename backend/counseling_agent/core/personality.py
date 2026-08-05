"""
大五人格分析服务 — 工具规则引擎 + LLM 评分融合
"""
import json
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

from counseling_agent.tools.personality_tool import personality_tool
from counseling_agent.services.llm import llm_service


class PersonalityService:
    """大五人格判定：工具标签 → LLM 补充评分 + 策略"""

    def analyze(self, dialog_text: str) -> Dict[str, Any]:
        # 1. 工具获取基础标签
        tool_result = personality_tool.judge_personality(dialog_text)
        tool_tag = tool_result["tag"]
        tool_style = tool_result["reply_style"]

        # 2. LLM 补充评分
        prompt = self._build_prompt(dialog_text, tool_tag, tool_style)
        try:
            response = llm_service.invoke(prompt, low_temp=True)
            result = json.loads(response.strip())
            for dim in ["N_score", "E_score", "O_score", "A_score", "C_score"]:
                result[dim] = max(0, min(10, result.get(dim, 5)))
            if tool_tag not in result.get("dominant_trait", ""):
                result["dominant_trait"] = f"{tool_tag}、{result.get('dominant_trait', '')}"
            result["reply_strategy"] = f"【核心风格：{tool_style}】{result.get('reply_strategy', '')}"
            return result
        except Exception as e:
            logger.warning("大五人格 LLM 补充失败，使用工具基础值 error=%s", e)
            return self._fallback_scores(tool_tag, tool_style)

    def _build_prompt(self, dialog_text: str, tool_tag: str, tool_style: str) -> str:
        return f"""# 任务
基于用户多轮对话和基础人格标签，完成大五人格判定，并给出心理咨询适配的回复策略。

# 基础人格标签（来自专业工具）
{tool_tag}（回复风格：{tool_style}）

# 大五人格定义（0-10分，10分最高）
1. 神经质（N）：情绪稳定性，高分=易焦虑/抑郁/易怒，低分=情绪稳定；
2. 外向性（E）：社交倾向，高分=外向/健谈，低分=内向/独处；
3. 开放性（O）：接受新事物，高分=开放/创新，低分=保守/固执；
4. 宜人性（A）：共情/合作，高分=友善/利他，低分=固执/自我；
5. 尽责性（C）：自律/规划，高分=严谨/有规划，低分=随性/散漫。

# 回复策略要求
1. 必须贴合基础人格标签的回复风格；
2. 针对每个维度的高分/低分，给出具体的心理咨询沟通规则；
3. 策略要具体可落地（3-5条）。

# 用户对话
{dialog_text}

# 输出要求
严格遵循JSON格式，无额外内容：
{{
    "N_score": x,
    "E_score": x,
    "O_score": x,
    "A_score": x,
    "C_score": x,
    "dominant_trait": "主导特征描述",
    "reply_strategy": "具体回复策略（分点）"
}}"""

    def _fallback_scores(self, tool_tag: str, tool_style: str) -> Dict[str, Any]:
        base_map = {
            "高焦虑敏感型": {"N_score": 8, "E_score": 3, "O_score": 4, "A_score": 5, "C_score": 4},
            "低内向安静型": {"N_score": 4, "E_score": 2, "O_score": 3, "A_score": 6, "C_score": 5},
            "高外向社交型": {"N_score": 3, "E_score": 8, "O_score": 7, "A_score": 7, "C_score": 5},
            "高亲和友善型": {"N_score": 3, "E_score": 5, "O_score": 6, "A_score": 9, "C_score": 6},
            "高尽责自律型": {"N_score": 2, "E_score": 4, "O_score": 5, "A_score": 6, "C_score": 9},
            "稳定普通型": {"N_score": 5, "E_score": 5, "O_score": 5, "A_score": 6, "C_score": 5},
        }
        scores = base_map.get(tool_tag, base_map["稳定普通型"])
        return {
            **scores,
            "dominant_trait": tool_tag,
            "reply_strategy": f"{tool_style}：温和低压力，不追问，给空间，优先情绪安抚",
        }


personality_service = PersonalityService()

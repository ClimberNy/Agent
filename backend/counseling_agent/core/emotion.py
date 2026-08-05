"""
情绪检测服务 — ModelScope StructBERT + LLM 兜底
"""
import json
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

from counseling_agent.services.llm import llm_service

EMOTION_LABELS = ["愤怒", "厌恶", "恐惧", "快乐", "中性", "悲伤", "惊讶"]


class EmotionService:
    """7 种情绪分类：愤怒/厌恶/恐惧/快乐/中性/悲伤/惊讶"""

    def __init__(self, model_name: str = "iic/nlp_structbert_emotion-classification_chinese-base"):
        self.classifier = None
        try:
            self.classifier = pipeline(Tasks.text_classification, model_name)
            logger.info("魔塔情绪模型加载完成")
        except Exception as e:
            logger.warning("魔塔情绪模型加载失败，将仅使用 LLM 兜底 error=%s", e)

    def detect(self, text: str) -> Dict[str, Any]:
        if self.classifier is not None:
            try:
                result = self.classifier(text)
                if isinstance(result, dict) and "labels" in result and "scores" in result:
                    labels, scores = result["labels"], result["scores"]
                    max_idx = scores.index(max(scores))
                    top = {"label": labels[max_idx], "score": scores[max_idx]}
                elif isinstance(result, list):
                    top = max(result, key=lambda x: x.get("score", 0))
                else:
                    top = result
                label = top["label"]
                confidence = round(top["score"], 4)

                explanation = llm_service.invoke(
                    f"基于用户输入：{text}，情绪模型判定为{label}（置信度{confidence}），"
                    f"请用1句话说明判定依据，贴合心理咨询场景。",
                    low_temp=True,
                )
                return {"label": label, "confidence": confidence, "explanation": explanation}
            except Exception as e:
                logger.warning("魔塔情绪模型调用失败，降级为 LLM 判定 error=%s", e)

        return self._llm_fallback(text)

    def _llm_fallback(self, text: str) -> Dict[str, Any]:
        prompt = (
            f"基于用户输入，从以下7种情绪中选择最匹配的一个，并给出置信度（0-1）和判定依据：\n"
            f"可选情绪：{','.join(EMOTION_LABELS)}\n"
            f"用户输入：{text}\n"
            f'输出格式严格遵循JSON：{{"label":"选中的情绪","confidence":0.xx,"explanation":"判定依据（1句话）"}}'
        )
        try:
            response = llm_service.invoke(prompt, low_temp=True)
            result = json.loads(response.strip())
            if result["label"] not in EMOTION_LABELS:
                result["label"] = "中性"
            return result
        except Exception as e:
            logger.warning("LLM 情绪判定失败，使用默认值 error=%s", e)
            return {"label": "中性", "confidence": 0.5, "explanation": "模型判定失败，默认中性"}


emotion_service = EmotionService()

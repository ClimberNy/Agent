"""
LLM 客户端封装 — 使用 openai 兼容接口（DashScope）
"""
from openai import OpenAI
from counseling_agent.config import settings


class LLMService:
    """LLM 调用服务"""

    def __init__(self):
        self.client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)

    def invoke(self, prompt: str, low_temp: bool = False) -> str:
        """调用 LLM 并返回文本内容"""
        temperature = 0.1 if low_temp else settings.llm_temperature
        max_tokens = 1024 if low_temp else settings.llm_max_tokens
        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or "抱歉，未能生成有效回复。"
        except Exception as e:
            raise RuntimeError(f"LLM 调用失败：{str(e)[:200]}")


# 全局单例
llm_service = LLMService()

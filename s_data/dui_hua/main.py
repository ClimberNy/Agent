import json
import os
import torch
from collections import Counter
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
# 新增LLM依赖（对接通义千问，可替换为其他LLM）
from langchain_openai import ChatOpenAI

# ===================== 全局配置（统一修改此处路径） =====================
# 模型路径
EMBEDDING_MODEL_PATH = r"C:\Agent\bge-large-zh"

# 1. 自杀风险向量库配置
SUICIDE_VECTOR_DB_PATH = r"C:\Agent\data\suicide_risk_vector_db"
SUICIDE_COLLECTION_NAME = "suicide_risk"

# 2. 专业咨询案例向量库配置（改为绝对路径，避免相对路径问题）
COUNSELING_DB_PATH = r"C:\Agent\data\counseling_agent_chroma_db"
COUNSELING_COLLECTION_NAME = "counseling_dialog_collection"

# 3. 人格向量库配置
PERSONALITY_JSON_PATH = r"C:\Agent\s_data\ren_ge\personality_config_v2.json"
PERSONALITY_DB_PATH = r"C:\Agent\data\personality_vector_db"
PERSONALITY_COLLECTION_NAME = "big5_personality"

# LLM 配置（通义千问）- 从环境变量读取
import os
LLM_CONFIG = {
    "model": os.getenv("LLM_MODEL", "qwen-turbo"),
    "api_key": os.getenv("LLM_API_KEY", ""),
    "base_url": os.getenv("LLM_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
    "temperature": 0.7,
    "max_tokens": 1024
}

# 设备配置
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ===================== 初始化模块（复用模型和客户端，避免重复加载） =====================
class VectorDBIntegrator:
    def __init__(self):
        # 1. 初始化BGE模型（全局复用）
        print(f"🔧 加载BGE模型（设备：{DEVICE}）...")
        self.model = SentenceTransformer(EMBEDDING_MODEL_PATH).to(DEVICE)
        print("✅ BGE模型加载完成")

        # 2. 初始化各向量库客户端
        self.suicide_client = self._init_chroma_client(SUICIDE_VECTOR_DB_PATH)
        self.counseling_client = self._init_chroma_client(COUNSELING_DB_PATH)
        self.personality_client = self._init_chroma_client(PERSONALITY_DB_PATH)

        # 3. 加载人格配置（用于人格判断）
        self.personality_config, self.feature_map = self._load_personality_config()

        # 4. 初始化LLM（对话生成）
        print("🔧 初始化LLM模型...")
        self.llm = ChatOpenAI(**LLM_CONFIG)
        print("✅ LLM模型初始化完成")

    def _init_chroma_client(self, db_path):
        """初始化Chroma客户端（通用方法）"""
        return chromadb.PersistentClient(
            path=db_path,
            settings=Settings(allow_reset=True, anonymized_telemetry=False)
        )

    def _load_personality_config(self):
        """加载人格配置（复用原有逻辑）"""
        if not os.path.exists(PERSONALITY_JSON_PATH):
            raise FileNotFoundError(f"人格配置文件不存在：{PERSONALITY_JSON_PATH}")

        with open(PERSONALITY_JSON_PATH, "r", encoding="utf-8") as f:
            config = json.load(f)

        # 构建特征映射
        feature_map = {}
        for item in config:
            tag = item["personality_tag"]
            feature_map[tag] = {
                "core": item["typical_expression"]["core_keywords"],
                "related": item["typical_expression"]["related_keywords"],
                "sentences": item["typical_expression"]["typical_sentences"],
                "style": item["llm_response_style"]
            }
        return config, feature_map

    # ===================== 1. 人格匹配模块（复用并整合原有逻辑） =====================
    def _calculate_rule_score(self, user_text):
        """计算人格规则得分"""
        user_text = user_text.lower()
        scores = {}
        for tag, feat in self.feature_map.items():
            core_score = sum(3 for w in feat["core"] if w in user_text)
            related_score = sum(2 for w in feat["related"] if w in user_text)
            sentence_score = sum(4 for s in feat["sentences"] if s in user_text)
            scores[tag] = core_score + related_score + sentence_score
        return scores

    def _query_personality_vector(self, user_text):
        """人格向量相似度查询"""
        collection = self.personality_client.get_collection(PERSONALITY_COLLECTION_NAME)
        user_emb = self.model.encode([user_text], convert_to_tensor=False).tolist()
        res = collection.query(query_embeddings=user_emb, n_results=1, include=["metadatas", "distances"])

        if not res["metadatas"][0]:
            return "内敛克制型", "温和低压力，不追问，给空间", 0.0
        distance = res["distances"][0][0]
        similarity = round(1 / (1 + distance), 4)
        tag = res["metadatas"][0][0]["tag"]
        style = res["metadatas"][0][0]["style"]
        return tag, style, similarity

    def _fuse_rule_and_vector(self, user_text):
        """融合规则+向量判断单句人格"""
        # 规则得分归一化
        rule_scores = self._calculate_rule_score(user_text)
        max_rule = max(rule_scores.values()) if max(rule_scores.values()) > 0 else 1
        norm_rule = {k: v / max_rule for k, v in rule_scores.items()}

        # 向量结果
        vec_tag, vec_style, vec_sim = self._query_personality_vector(user_text)
        vec_score = {k: vec_sim if k == vec_tag else 0 for k in rule_scores.keys()}

        # 加权融合：规则60% + 向量40%
        fused = {k: 0.6 * norm_rule[k] + 0.4 * vec_score[k] for k in rule_scores.keys()}
        max_fused = max(fused.values())

        # 混合人格判断
        mixed_tags = [k for k, v in fused.items() if v >= max_fused * 0.8]
        if len(mixed_tags) >= 2:
            final_tag = " + ".join(mixed_tags)
            final_style = "；".join([self.feature_map[k]["style"] for k in mixed_tags])
        else:
            final_tag = max(fused, key=fused.get)
            final_style = self.feature_map[final_tag]["style"]
        return final_tag, final_style, fused

    def get_chat_history_messages(self, chat_history, limit=5):
        """解析多轮聊天记录，提取最近N条有效发言"""
        if isinstance(chat_history, str):
            chat_history = [msg.strip() for msg in chat_history.split("\n") if msg.strip()]
        valid_msgs = [msg for msg in chat_history if msg.strip()]
        return valid_msgs[-limit:]

    def match_personality(self, chat_history):
        """核心：多轮聊天记录人格匹配"""
        recent_msgs = self.get_chat_history_messages(chat_history, limit=5)
        if not recent_msgs:
            return {
                "final_tag": "内敛克制型",
                "reply_style": "温和低压力，不追问，给空间",
                "detail": "无有效聊天记录，默认人格类型",
                "vector_query_detail": "无向量查询数据"
            }

        # 统计每条消息的人格标签
        msg_tags = []
        vec_sims = []
        for msg in recent_msgs:
            tag, style, sim = self._fuse_rule_and_vector(msg)
            msg_tags.append(tag)
            vec_sims.append(sim)

        # 历史高频人格
        tag_counter = Counter(msg_tags)
        trend_tag = tag_counter.most_common(1)[0][0]
        trend_count = tag_counter.most_common(1)[0][1]

        # 最新消息人格
        latest_msg = recent_msgs[-1]
        current_tag, current_style, current_sim = self._fuse_rule_and_vector(latest_msg)

        # 融合结果
        if current_tag == trend_tag or trend_count >= 3:
            final_tag = trend_tag
            final_style = current_style
            detail = f"历史高频人格：{trend_tag}（出现{trend_count}次），与最新消息人格一致"
        else:
            final_tag = f"{trend_tag}（当前倾向{current_tag}）"
            trend_style = self.feature_map[trend_tag]["style"]
            final_style = f"以{trend_tag}风格为主：{trend_style[:50]}...；结合{current_tag}风格：{current_style[:50]}..."
            detail = f"历史高频人格：{trend_tag}（出现{trend_count}次），最新消息倾向：{current_tag}"

        return {
            "final_tag": final_tag,
            "reply_style": final_style,
            "detail": detail,
            "vector_query_detail": f"最新消息人格向量相似度：{current_sim}"
        }

    # ===================== 2. 自杀风险判断模块 =====================
    def judge_suicide_risk(self, chat_history, n_results=3, threshold=0.7):
        """
        基于聊天记录判断自杀风险（匹配多组样本）
        :param chat_history: 多轮聊天记录（列表/字符串）
        :param n_results: 检索相似样本数（多组）
        :param threshold: 相似度阈值（1/(1+distance)）
        :return: 风险判断结果
        """
        # 解析聊天记录，拼接成检索文本
        recent_msgs = self.get_chat_history_messages(chat_history, limit=5)
        if not recent_msgs:
            return {
                "risk_flag": False,
                "risk_level": "无",
                "similar_samples": [],
                "detail": "无有效聊天记录，无法判断"
            }
        search_text = " ".join(recent_msgs)

        # 向量检索自杀风险样本
        collection = self.suicide_client.get_collection(SUICIDE_COLLECTION_NAME)
        user_emb = self.model.encode([search_text], normalize_embeddings=True).tolist()
        res = collection.query(
            query_embeddings=user_emb,
            n_results=n_results,
            include=["metadatas", "documents", "distances"]
        )

        # 解析检索结果（仅保留内容和相似度，不依赖标签）
        similar_samples = []
        total_risk = 0
        for i in range(len(res["metadatas"][0])):
            distance = res["distances"][0][i]
            similarity = round(1 / (1 + distance), 4)
            sample = {
                "similarity": similarity,
                "suicide_risk": res["metadatas"][0][i]["suicide_risk"],
                "original_text": res["documents"][0][i][:200] + "..." if len(res["documents"][0][i])>200 else res["documents"][0][i]
            }
            similar_samples.append(sample)
            if similarity >= threshold:
                total_risk += int(res["metadatas"][0][i]["suicide_risk"])

        # 判断风险等级
        if total_risk >= 1:
            risk_flag = True
            risk_level = "高" if total_risk == n_results else "中"
        else:
            risk_flag = False
            risk_level = "低"

        return {
            "risk_flag": risk_flag,
            "risk_level": risk_level,
            "similar_samples": similar_samples,
            "detail": f"检索到{n_results}条相似样本，其中高风险样本数：{total_risk}"
        }

    # ===================== 3. 专业咨询案例检索模块（核心修改：仅按内容匹配，多组） =====================
    def retrieve_counseling_case(self, chat_history, n_results=3):
        """
        检索相似的专业心理咨询案例（仅按对话内容相似度，匹配多组，不依赖标签）
        :param chat_history: 多轮聊天记录（列表/字符串）
        :param n_results: 检索案例数（多组）
        :return: 相似案例结果
        """
        # 解析聊天记录，提取用户核心问题
        recent_msgs = self.get_chat_history_messages(chat_history, limit=5)
        if not recent_msgs:
            return {
                "cases": [],
                "detail": "无有效聊天记录，无法检索案例"
            }
        search_text = " ".join(recent_msgs)

        # 向量检索咨询案例（仅按内容相似度，不过滤标签）
        collection = self.counseling_client.get_collection(COUNSELING_COLLECTION_NAME)
        user_emb = self.model.encode([search_text], normalize_embeddings=True).tolist()
        res = collection.query(
            query_embeddings=user_emb,
            n_results=n_results,
            include=["documents", "distances"]  # 去掉tag依赖，仅保留内容和距离
        )

        # 解析案例结果（仅保留内容和相似度，不显示标签）
        cases = []
        for i in range(len(res["documents"][0])):
            distance = res["distances"][0][i]
            similarity = round(1 / (1 + distance), 4)
            # 仅保留对话内容，去掉标签相关字段
            case = {
                "similarity": similarity,
                "full_dialog": res["documents"][0][i]
            }
            cases.append(case)

        return {
            "cases": cases,
            "detail": f"检索到{n_results}条相似专业咨询对话（仅按内容相似度匹配）"
        }

    # ===================== 4. 提示词生成模块（整合所有向量结果） =====================
    def generate_prompt(self, user_query, personality_result, suicide_result, counseling_cases):
        """
        生成提示词：整合人格、自杀风险、多组相似对话
        """
        # 拼接多组相似咨询对话（仅内容，无标签）
        reference_dialogs = ""
        for idx, case in enumerate(counseling_cases["cases"], 1):
            dialog_snippet = case["full_dialog"][:500] + "..." if len(case["full_dialog"]) > 500 else case["full_dialog"]
            reference_dialogs += f"\n【参考对话{idx}（相似度{case['similarity']}）】：\n{dialog_snippet}\n"

        # 构建提示词
        prompt = f"""
# 角色定位
你是一位精通理情行为疗法（REBT）的专业心理咨询师，需结合以下信息回复来访者。

# 关键信息
1. 来访者人格类型：{personality_result['final_tag']}
2. 推荐回复风格：{personality_result['reply_style']}
3. 自杀风险等级：{suicide_result['risk_level']}（{"⚠️ 高风险需优先干预" if suicide_result['risk_flag'] else "低风险正常咨询"}）

# 参考相似咨询对话（仅按内容相似度匹配）
{reference_dialogs if reference_dialogs else "无相似对话参考"}

# 来访者当前问题
{user_query}

# 回复要求
1. 严格遵循REBT疗法逻辑（识别非理性信念→挑战不合理认知→建立理性思维）；
2. 贴合来访者人格的回复风格，共情且专业；
3. 若为高自杀风险，优先引导求助，语气温和且坚定；
4. 仅针对当前问题回复，不偏离主题，语言通俗易懂。

请输出你的专业回复：
        """.strip()
        return prompt

    # ===================== 5. 对话交互核心入口 =====================
    def chat_mode(self):
        """
        对话模式：持续接收用户输入 → 向量查询 → 生成提示词 → 输出最终回答
        """
        print("="*80)
        print("🎯 心理咨询对话助手（基于向量库匹配）")
        print("💡 输入问题获取专业回复，输入「退出/exit/q」结束对话")
        print("="*80 + "\n")

        while True:
            # 1. 接收用户输入
            user_input = input("🙋 你：").strip()
            if user_input.lower() in ["退出", "exit", "q"]:
                print("👋 对话结束，祝你心情愉快！")
                break
            if not user_input:
                print("⚠️ 请输入有效的问题内容！\n")
                continue

            # 2. 执行所有向量查询
            print("\n🔍 正在执行向量库查询...")
            # 人格匹配
            personality_result = self.match_personality([user_input])
            # 自杀风险判断
            suicide_result = self.judge_suicide_risk([user_input])
            # 专业咨询案例检索
            counseling_cases = self.retrieve_counseling_case([user_input])

            # 3. 打印向量查询结果（格式化）
            print("\n" + "-"*50 + " 向量查询结果 " + "-"*50)
            # 3.1 人格匹配结果
            print("\n📌 人格匹配向量查询：")
            print(f"   最终人格标签：{personality_result['final_tag']}")
            print(f"   向量相似度：{personality_result['vector_query_detail']}")
            print(f"   推荐回复风格：{personality_result['reply_style'][:100]}...")

            # 3.2 自杀风险向量查询
            print("\n📌 自杀风险向量查询：")
            print(f"   风险等级：{suicide_result['risk_level']}")
            print(f"   匹配样本数：{len(suicide_result['similar_samples'])}")
            for idx, sample in enumerate(suicide_result['similar_samples'], 1):
                print(f"   样本{idx}：相似度{sample['similarity']} | 风险标签{sample['suicide_risk']}")
                print(f"   内容片段：{sample['original_text'][:100]}...")

            # 3.3 专业咨询案例向量查询（仅内容，无标签）
            print("\n📌 专业咨询对话向量查询（仅内容匹配）：")
            print(f"   匹配案例数：{len(counseling_cases['cases'])}")
            for idx, case in enumerate(counseling_cases['cases'], 1):
                print(f"   案例{idx}：相似度{case['similarity']}")
                print(f"   对话片段：{case['full_dialog'][:200]}...")

            # 4. 生成提示词并打印
            print("\n" + "-"*50 + " 生成的提示词 " + "-"*50)
            prompt = self.generate_prompt(user_input, personality_result, suicide_result, counseling_cases)
            print(prompt)

            # 5. 生成最终回答并打印
            print("\n" + "-"*50 + " 最终回答 " + "-"*50)
            try:
                response = self.llm.invoke(prompt)
                print(f"\n🤖 咨询师：{response.content}\n")
            except Exception as e:
                print(f"\n❌ 回答生成失败：{str(e)[:200]}\n")

            print("="*80 + "\n")

# ===================== 启动入口 =====================
if __name__ == "__main__":
    try:
        # 初始化整合器
        integrator = VectorDBIntegrator()
        # 启动对话模式
        integrator.chat_mode()
    except Exception as e:
        print(f"❌ 程序启动失败：{str(e)}")
        print("💡 检查项：1. 向量库路径是否正确 2. 人格配置文件是否存在 3. LLM API Key是否有效")
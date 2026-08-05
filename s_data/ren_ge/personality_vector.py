import json
import os
from collections import Counter
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# ===================== 路径配置（修改为你的绝对路径）=====================
PERSONALITY_JSON_PATH = "C:\\Agent\\s_data\\ren_ge\\personality_config_v2.json"
CHROMA_DB_PATH = "C:\\Agent\\data\\personality_vector_db"
EMBEDDING_MODEL_PATH = "C:\\Agent\\bge-large-zh"
COLLECTION_NAME = "big5_personality"


# ===================== 1. 加载人格配置 =====================
def load_personality_config():
    """加载优化后的人格配置，返回配置列表+特征映射"""
    if not os.path.exists(PERSONALITY_JSON_PATH):
        raise FileNotFoundError(f"配置文件不存在：{PERSONALITY_JSON_PATH}")

    with open(PERSONALITY_JSON_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    # 构建特征映射（方便规则判断）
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


# ===================== 2. 初始化向量化模型 =====================
def init_embedding_model():
    """初始化bge-large-zh模型"""
    print(f"加载模型：{EMBEDDING_MODEL_PATH}")
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)
    print("✅ 模型加载完成")
    return model


# ===================== 3. 构建向量库（仅需运行一次）=====================
def build_personality_vector_db():
    """构建人格向量库（兼容低版本chroma，无报错）"""
    config, _ = load_personality_config()
    model = init_embedding_model()

    # 整合人格文本
    texts = []
    metadatas = []
    ids = []
    for idx, item in enumerate(config):
        tag = item["personality_tag"]
        core = "、".join(item["typical_expression"]["core_keywords"])
        related = "、".join(item["typical_expression"]["related_keywords"])
        sentences = "；".join(item["typical_expression"]["typical_sentences"])
        style = item["llm_response_style"]

        merged_text = f"""
人格类型：{tag}
核心特征词：{core}
关联特征词：{related}
典型对话：{sentences}
回复风格：{style}
        """.strip()

        texts.append(merged_text)
        metadatas.append({"tag": tag, "style": style})
        ids.append(f"person_{idx + 1}")

    # 初始化Chroma（删除不兼容参数）
    client = chromadb.PersistentClient(
        path=CHROMA_DB_PATH,
        settings=Settings(allow_reset=True, anonymized_telemetry=False)
    )

    # 删除旧集合，重建新集合
    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass
    collection = client.create_collection(name=COLLECTION_NAME)

    # 向量化入库
    embeddings = model.encode(texts, convert_to_tensor=False).tolist()
    collection.add(embeddings=embeddings, documents=texts, metadatas=metadatas, ids=ids)
    print(f"✅ 向量库构建完成：{CHROMA_DB_PATH}")


# ===================== 4. 规则加权得分计算 =====================
def calculate_rule_score(user_text, feature_map):
    """计算用户文本的规则加权得分"""
    user_text = user_text.lower()
    scores = {}
    for tag, feat in feature_map.items():
        core_score = sum(3 for w in feat["core"] if w in user_text)
        related_score = sum(2 for w in feat["related"] if w in user_text)
        sentence_score = sum(4 for s in feat["sentences"] if s in user_text)
        scores[tag] = core_score + related_score + sentence_score
    return scores


# ===================== 5. 向量相似度查询 =====================
def query_vector_similarity(user_text):
    """向量相似度查询（兼容低版本，手动修正相似度）"""
    model = init_embedding_model()
    client = chromadb.PersistentClient(
        path=CHROMA_DB_PATH,
        settings=Settings(allow_reset=True, anonymized_telemetry=False)
    )
    collection = client.get_collection(COLLECTION_NAME)

    user_emb = model.encode([user_text], convert_to_tensor=False).tolist()
    res = collection.query(query_embeddings=user_emb, n_results=1, include=["metadatas", "distances"])

    if not res["metadatas"][0]:
        return "内敛克制型", "温和低压力，不追问，给空间", 0.0
    distance = res["distances"][0][0]
    similarity = round(1 / (1 + distance), 4)  # 手动修正相似度
    tag = res["metadatas"][0][0]["tag"]
    style = res["metadatas"][0][0]["style"]
    return tag, style, similarity


# ===================== 6. 规则+向量融合判断 =====================
def fuse_rule_and_vector(user_text):
    """融合规则+向量，判断单句人格"""
    _, feature_map = load_personality_config()
    # 规则得分归一化
    rule_scores = calculate_rule_score(user_text, feature_map)
    max_rule = max(rule_scores.values()) if max(rule_scores.values()) > 0 else 1
    norm_rule = {k: v / max_rule for k, v in rule_scores.items()}

    # 向量结果
    vec_tag, vec_style, vec_sim = query_vector_similarity(user_text)
    vec_score = {k: vec_sim if k == vec_tag else 0 for k in rule_scores.keys()}

    # 加权融合：规则60% + 向量40%
    fused = {k: 0.6 * norm_rule[k] + 0.4 * vec_score[k] for k in rule_scores.keys()}
    max_fused = max(fused.values())

    # 混合人格判断
    mixed_tags = [k for k, v in fused.items() if v >= max_fused * 0.8]
    if len(mixed_tags) >= 2:
        final_tag = " + ".join(mixed_tags)
        final_style = "；".join([feature_map[k]["style"] for k in mixed_tags])
    else:
        final_tag = max(fused, key=fused.get)
        final_style = feature_map[final_tag]["style"]
    return final_tag, final_style, fused


# ===================== 7. 核心优化：处理多轮聊天记录 =====================
def get_chat_history_messages(chat_history, limit=5):
    """
    解析多轮聊天记录，提取用户最近N条有效发言
    :param chat_history: 聊天记录，支持2种格式：
                         1. 列表格式：["我最近焦虑...", "我梳理了问题..."]（推荐）
                         2. 字符串格式："我最近焦虑...\n我梳理了问题..."（换行分隔）
    :param limit: 取最近N条，默认5条
    :return: 最近limit条用户发言列表
    """
    # 处理字符串格式的聊天记录（换行分隔）
    if isinstance(chat_history, str):
        chat_history = [msg.strip() for msg in chat_history.split("\n") if msg.strip()]
    # 处理列表格式，过滤空消息，取最近limit条
    valid_msgs = [msg for msg in chat_history if msg.strip()]
    return valid_msgs[-limit:]  # 取最后N条（最新的N条）


def process_chat_history(chat_history):
    """
    核心函数：传入多轮聊天记录，输出最终人格判断
    :param chat_history: 多轮聊天记录（列表/字符串）
    :return: 最终人格标签、回复风格
    """
    # 1. 解析聊天记录，提取最近5条有效消息
    recent_msgs = get_chat_history_messages(chat_history, limit=5)
    if not recent_msgs:
        return "内敛克制型", "温和低压力，不追问，给空间"

    # 2. 计算每条消息的人格标签
    msg_tags = []
    for msg in recent_msgs:
        tag, _, _ = fuse_rule_and_vector(msg)
        msg_tags.append(tag)

    # 3. 统计历史高频人格（核心：历史上下文加权）
    tag_counter = Counter(msg_tags)
    trend_tag = tag_counter.most_common(1)[0][0]  # 出现次数最多的人格
    trend_count = tag_counter.most_common(1)[0][1]  # 出现次数

    # 4. 计算最新一条消息的人格（当前倾向）
    latest_msg = recent_msgs[-1]
    current_tag, current_style, _ = fuse_rule_and_vector(latest_msg)

    # 5. 融合历史+当前，输出最终结果
    if current_tag == trend_tag or trend_count >= 3:  # 历史占优/一致
        final_tag = trend_tag
        final_style = current_style
    else:  # 混合倾向
        final_tag = f"{trend_tag}（当前倾向{current_tag}）"
        # 融合两种风格
        _, feature_map = load_personality_config()
        trend_style = feature_map[trend_tag]["style"]
        final_style = f"以{trend_tag}风格为主：{trend_style[:50]}...；结合{current_tag}风格：{current_style[:50]}..."

    return final_tag, final_style


# ===================== 8. 测试入口（多轮聊天记录测试）=====================
if __name__ == "__main__":
    # 首次运行构建向量库，之后可注释掉
    build_personality_vector_db()

    # ===================== 测试1：列表格式的多轮聊天记录（焦虑+理性混合）=====================
    print("===== 测试1：列表格式多轮聊天记录 =====")
    chat_history_list = [
        "我最近好焦虑，总怕毕设做不完",
        "但我冷静想了想，核心问题是进度安排不合理",
        "压力大到失眠，不过我拆解了任务，制定了时间表",
        "还是有点慌，但按步骤执行，应该能按时完成",
        "我梳理了所有卡点，调整节奏就能解决当前的问题"
    ]
    final_tag1, final_style1 = process_chat_history(chat_history_list)
    print(f"聊天记录：{chat_history_list}")
    print(f"最终人格标签：{final_tag1}")
    print(f"推荐回复风格：{final_style1[:150]}...\n")

    # ===================== 测试2：字符串格式的多轮聊天记录（纯外向倾诉）=====================
    print("===== 测试2：字符串格式多轮聊天记录 =====")
    chat_history_str = """
我跟你说，我今天真的被同事气死了！
他自己做错事，居然把锅全甩给我，太离谱了
老板还信了他的话，把我当众批评，我超委屈
我真的绷不住了，凭什么坏人总能逍遥法外啊
越想越气，我必须把这件事从头到尾吐槽完！
    """.strip()
    final_tag2, final_style2 = process_chat_history(chat_history_str)
    print(f"聊天记录：{chat_history_str}")
    print(f"最终人格标签：{final_tag2}")
    print(f"推荐回复风格：{final_style2[:150]}...\n")

    # ===================== 测试3：短多轮（理性+内敛混合）=====================
    print("===== 测试3：短多轮聊天记录 =====")
    chat_history_short = [
        "没事，我自己分析了问题，找到原因了",
        "不用帮忙，我梳理了方案，自己能执行",
        "就那样，没什么大问题，调整一下就好"
    ]
    final_tag3, final_style3 = process_chat_history(chat_history_short)
    print(f"聊天记录：{chat_history_short}")
    print(f"最终人格标签：{final_tag3}")
    print(f"推荐回复风格：{final_style3[:150]}...")
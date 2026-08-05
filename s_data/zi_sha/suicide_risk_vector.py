import json
import os
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# ===================== 路径配置（和你的目录完全对齐）=====================
# 自杀分类数据集路径
SUICIDE_JSON_PATH = r"C:\Agent\s_data\zi_sha\suicide_classification.json"
# 向量数据库保存路径
SUICIDE_VECTOR_DB_PATH = r"C:\Agent\data\suicide_risk_vector_db"
# 你已有的BGE模型路径
EMBEDDING_MODEL_PATH = r"C:\Agent\bge-large-zh"
# 向量库集合名
COLLECTION_NAME = "suicide_risk"

def load_suicide_dataset():
    """加载自杀分类JSON数据集"""
    with open(SUICIDE_JSON_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)
    print(f"✅ 加载自杀数据集，共 {len(dataset)} 条数据")
    return dataset

def build_suicide_vector_db():
    """构建自杀风险向量数据库"""
    # 1. 加载数据集
    dataset = load_suicide_dataset()
    if not dataset:
        print("❌ 无有效数据，无法构建向量库")
        return

    # 2. 初始化BGE向量模型
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)
    print("✅ BGE模型加载完成")

    # 3. 准备向量化数据
    texts = []
    metadatas = []
    ids = []
    for item in dataset:
        texts.append(item["comment"])
        metadatas.append({
            "suicide_risk": item["suicide_risk"],  # 保留自杀风险标签0/1
            "original_id": item["id"]              # 保留原始ID
        })
        ids.append(f"suicide_{item['id']}")  # 唯一ID标识

    # 4. 向量化（批量处理，提升效率）
    print("🔄 正在向量化自杀言论...")
    embeddings = model.encode(
        texts,
        convert_to_tensor=False,
        show_progress_bar=True,  # 显示进度条，便于观察
        normalize_embeddings = True
    ).tolist()

    # 5. 初始化Chroma客户端
    client = chromadb.PersistentClient(
        path=SUICIDE_VECTOR_DB_PATH,
        settings=Settings(allow_reset=True, anonymized_telemetry=False)
    )

    # 6. 重建集合（避免旧数据干扰）
    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass
    collection = client.create_collection(name=COLLECTION_NAME)

    # 7. 批量入库
    collection.add(
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
        ids=ids

    )

    print(f"\n🎉 自杀风险向量库构建完成！")
    print(f"📊 入库数据量：{len(dataset)} 条")
    print(f"💾 向量库路径：{SUICIDE_VECTOR_DB_PATH}")
    print(f"🏷️  集合名称：{COLLECTION_NAME}")

if __name__ == "__main__":
    build_suicide_vector_db()
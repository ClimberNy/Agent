"""
构建人格向量库
Usage: python -m scripts.build_personality_db
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from counseling_agent.config import settings as cfg


def build():
    json_path = "data/datasets/personality_config_v2.json"
    if not os.path.exists(json_path):
        print(f"❌ 配置文件不存在：{json_path}")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    # 提取人格配置部分
    personality_items = config.get("big5_personality_recognition", {})
    dialogs = personality_items.get("big5_3round_dialog", [])

    model = SentenceTransformer(cfg.embedding_model_path)
    client = chromadb.PersistentClient(
        path=cfg.personality_db_path,
        settings=Settings(allow_reset=True, anonymized_telemetry=False),
    )

    collection_name = "big5_personality"
    try:
        client.delete_collection(collection_name)
    except ValueError:
        pass
    collection = client.create_collection(name=collection_name)

    texts, metadatas, ids_list = [], [], []
    for idx, item in enumerate(dialogs):
        text = f"人格标签：{item['label']}。对话：{'；'.join(item['rounds'])}"
        texts.append(text)
        metadatas.append({"tag": item["label"], "dialog_id": item["dialog_id"]})
        ids_list.append(f"person_{idx + 1}")

    embeddings = model.encode(texts, convert_to_tensor=False).tolist()
    collection.add(embeddings=embeddings, documents=texts, metadatas=metadatas, ids=ids_list)
    print(f"✅ 人格向量库构建完成：{cfg.personality_db_path}（{len(dialogs)} 条）")


if __name__ == "__main__":
    build()

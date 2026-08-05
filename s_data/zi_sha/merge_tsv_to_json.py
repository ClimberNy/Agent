import os
import json
import csv

def convert_and_merge_tsv_to_json():
    # 所有待处理的TSV文件名
    tsv_files = [
        "fold1_twoClass.tsv",
        "fold2_twoClass.tsv",
        "fold3_twoClass.tsv",
        "fold4_twoClass.tsv",
        "fold5_twoClass.tsv",
        "testdata_twoClass.tsv"
    ]
    output_json = "suicide_classification.json"
    merged_data = []
    global_id = 1  # 全局唯一ID，跨文件

    for tsv_file in tsv_files:
        if not os.path.exists(tsv_file):
            print(f"⚠️ 跳过不存在的文件：{tsv_file}")
            continue

        try:
            # 尝试UTF-8编码读取
            with open(tsv_file, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f, delimiter="\t", fieldnames=["comment", "twoClass"])
                for row in reader:
                    comment = row["comment"].strip() if row["comment"] else ""
                    two_class = row["twoClass"].strip() if row["twoClass"] else ""
                    # 过滤无效行：评论为空 或 twoClass不是0/1
                    if not comment or two_class not in ["0", "1"]:
                        continue
                    merged_data.append({
                        "id": global_id,
                        "comment": comment,
                        "suicide_risk": int(two_class)
                    })
                    global_id += 1
        except UnicodeDecodeError:
            # 兼容GBK编码
            with open(tsv_file, "r", encoding="gbk", newline="") as f:
                reader = csv.DictReader(f, delimiter="\t", fieldnames=["comment", "twoClass"])
                for row in reader:
                    comment = row["comment"].strip() if row["comment"] else ""
                    two_class = row["twoClass"].strip() if row["twoClass"] else ""
                    if not comment or two_class not in ["0", "1"]:
                        continue
                    merged_data.append({
                        "id": global_id,
                        "comment": comment,
                        "suicide_risk": int(two_class)
                    })
                    global_id += 1
        print(f"✅ 处理完成：{tsv_file}")

    # 写入最终合并的JSON文件
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(merged_data, f, ensure_ascii=False, indent=2)
    print(f"\n🎉 合并完成！共 {len(merged_data)} 条数据")
    print(f"💾 输出文件：{output_json}")

if __name__ == "__main__":
    convert_and_merge_tsv_to_json()
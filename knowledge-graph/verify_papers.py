# -*- coding: utf-8 -*-
"""验证生成的12个JSON文件有效性与字段完整性"""
import json
import os
from pathlib import Path

BASE = Path(__file__).parent
DISCS = [
    "discipline_06_ai_ml",
    "discipline_07_hci",
    "discipline_08_control_theory",
    "discipline_09_distributed_systems",
    "discipline_10_networking",
    "discipline_11_security",
]
REQUIRED = {
    "id", "title", "authors", "arxiv", "year",
    "discipline", "summary", "key_findings",
    "ai_os_relevance", "tags",
}

total = 0
print("=" * 72)
header = "文件".ljust(58) + "数量".rjust(6) + "  " + "大小KB".rjust(8)
print(header)
print("-" * 72)

for d in DISCS:
    for b in ["paper_batch_01.json", "paper_batch_02.json"]:
        p = BASE / d / "papers" / b
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        n = len(data)
        total += n
        size_kb = os.path.getsize(p) / 1024
        for i, item in enumerate(data):
            missing = REQUIRED - set(item.keys())
            assert not missing, f"{p} 第{i}条缺字段: {missing}"
            assert isinstance(item["authors"], list) and len(item["authors"]) >= 1
            assert isinstance(item["key_findings"], list) and len(item["key_findings"]) >= 1
            assert isinstance(item["tags"], list) and len(item["tags"]) >= 1
            assert isinstance(item["year"], int) and 2020 <= item["year"] <= 2026
            assert isinstance(item["title"], str) and len(item["title"]) > 5
            assert isinstance(item["summary"], str) and len(item["summary"]) > 10
            assert isinstance(item["ai_os_relevance"], str) and len(item["ai_os_relevance"]) > 5
        rel = p.relative_to(BASE)
        line = str(rel).ljust(58) + str(n).rjust(6) + "  " + f"{size_kb:.1f}".rjust(8)
        print(line)

print("-" * 72)
print(f"总计: {total} 篇论文, 全部JSON有效, 字段完整")
print()

# 各学科子领域分布统计
print("各学科子领域分布（batch_01）:")
for d in DISCS:
    p = BASE / d / "papers" / "paper_batch_01.json"
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    from collections import Counter
    c = Counter(item["discipline"] for item in data)
    print(f"  {d}:")
    for k, v in sorted(c.items()):
        print(f"    {k}: {v}")

print()
print("样本条目 (discipline_06_ai_ml/papers/paper_batch_01.json 第一篇):")
with open(BASE / DISCS[0] / "papers" / "paper_batch_01.json", encoding="utf-8") as f:
    sample = json.load(f)[0]
print(json.dumps(sample, ensure_ascii=False, indent=2))

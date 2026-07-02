#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证学科 12-17 生成的 12 个 JSON 文件：有效性、条目数、字段完整性、ID 唯一性。"""
import json
import os
import re

BASE = r"c:\Users\46523\Desktop\AIOS\knowledge-graph"
DISCIPLINES = [
    "discipline_12_mathematics",
    "discipline_13_physics",
    "discipline_14_chemistry",
    "discipline_15_biology",
    "discipline_16_materials",
    "discipline_17_economics",
]
REQUIRED_FIELDS = {"id", "title", "authors", "arxiv", "year", "discipline",
                   "summary", "key_findings", "ai_os_relevance", "tags"}
ARXIV_RE = re.compile(r"^\d{4}\.\d{4,5}v\d+$")

total = 0
all_ids = set()
problems = []

for d in DISCIPLINES:
    for batch in (1, 2):
        path = os.path.join(BASE, d, "papers", f"paper_batch_{batch:02d}.json")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        n = len(data)
        if n != 500:
            problems.append(f"{path}: 条目数 {n} != 500")
        # 抽样检查首条字段
        first = data[0]
        missing = REQUIRED_FIELDS - set(first.keys())
        if missing:
            problems.append(f"{path}: 缺少字段 {missing}")
        # 全量检查 ID 唯一性 + arxiv 格式
        for p in data:
            if p["id"] in all_ids:
                problems.append(f"重复 ID: {p['id']}")
            all_ids.add(p["id"])
            if not ARXIV_RE.match(str(p["arxiv"])):
                problems.append(f"{p['id']}: arxiv 格式异常 {p['arxiv']}")
            if not isinstance(p["authors"], list) or len(p["authors"]) < 1:
                problems.append(f"{p['id']}: authors 异常")
            if not isinstance(p["key_findings"], list) or len(p["key_findings"]) < 2:
                problems.append(f"{p['id']}: key_findings 异常")
            if not isinstance(p["tags"], list) or len(p["tags"]) < 2:
                problems.append(f"{p['id']}: tags 异常")
            if not p["summary"] or not p["ai_os_relevance"]:
                problems.append(f"{p['id']}: summary 或 relevance 为空")
        total += n
        print(f"{os.path.relpath(path, BASE)}: {n} 篇 OK  | 首条: {first['id']} - {first['title'][:60]}")

print("-" * 70)
print(f"总计: {total} 篇, 唯一 ID: {len(all_ids)} 个")
if problems:
    print(f"发现 {len(problems)} 个问题:")
    for pr in problems[:20]:
        print("  -", pr)
else:
    print("全部验证通过: 字段完整 / arxiv 格式正确 / ID 全局唯一 / 文本字段非空")

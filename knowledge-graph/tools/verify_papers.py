#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证生成的论文 JSON 文件: 有效性、条目数、字段完整性、ID 唯一性."""
import json
import glob
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FIELDS = ["id", "title", "authors", "arxiv", "year",
                   "discipline", "summary", "key_findings",
                   "ai_os_relevance", "tags"]

TARGET_DISCIPLINES = [
    "discipline_01_os_kernels",
    "discipline_02_compilers",
    "discipline_03_comp_arch",
    "discipline_04_databases",
    "discipline_05_formal_methods",
]


def main():
    files = sorted(glob.glob(str(ROOT / "discipline_0*" / "papers" / "paper_batch_*.json")))
    # 仅验证目标 5 学科
    files = [f for f in files
             if any(d in f for d in TARGET_DISCIPLINES)]

    print("=" * 64)
    print(f"验证目标: 5 学科 x 2 文件 = 10 个 JSON 文件")
    print("=" * 64)
    total = 0
    all_ids = set()
    dup_ids = 0
    problems = []

    for f in files:
        rel = os.path.relpath(f, ROOT)
        try:
            with open(f, encoding="utf-8") as fp:
                data = json.load(fp)
        except json.JSONDecodeError as e:
            problems.append(f"{rel}: JSON 解析失败 - {e}")
            continue

        if not isinstance(data, list):
            problems.append(f"{rel}: 顶层不是数组")
            continue

        n = len(data)
        total += n
        size_kb = os.path.getsize(f) / 1024

        # 检查每篇字段
        field_issues = 0
        for i, p in enumerate(data):
            for fld in REQUIRED_FIELDS:
                if fld not in p:
                    field_issues += 1
                    if field_issues <= 2:
                        problems.append(f"{rel}[{i}]: 缺字段 {fld}")
            # ID 唯一性
            pid = p.get("id")
            if pid in all_ids:
                dup_ids += 1
                if dup_ids <= 3:
                    problems.append(f"{rel}: ID 重复 {pid}")
            else:
                all_ids.add(pid)
            # 类型校验
            if not isinstance(p.get("authors"), list):
                field_issues += 1
            if not isinstance(p.get("key_findings"), list):
                field_issues += 1
            if not isinstance(p.get("tags"), list):
                field_issues += 1
            if not isinstance(p.get("year"), int):
                field_issues += 1
            if not (isinstance(p.get("arxiv"), str) or p.get("arxiv") is None):
                field_issues += 1

        status = "OK" if field_issues == 0 else f"字段问题 {field_issues}"
        print(f"  {rel}: {n} 篇, {size_kb:.1f} KB, {status}")

    print("-" * 64)
    print(f"总计: {total} 篇论文, {len(files)} 个文件")
    print(f"全局唯一 ID: {len(all_ids)} 个, 重复 ID: {dup_ids} 个")
    if problems:
        print(f"\n发现 {len(problems)} 个问题 (前 10):")
        for p in problems[:10]:
            print(f"  - {p}")
        sys.exit(1)
    else:
        print("\n✅ 全部验证通过: JSON 有效, 字段完整, ID 唯一")


if __name__ == "__main__":
    main()

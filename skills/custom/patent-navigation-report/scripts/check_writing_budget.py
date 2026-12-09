#!/usr/bin/env python3
"""Check per-chapter writing budgets before the report is merged."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

CJK_RE = re.compile(r"[\u3400-\u9fff]")


def cjk_count(path: Path) -> int:
    return len(CJK_RE.findall(path.read_text(encoding="utf-8-sig")))


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def main() -> int:
    parser = argparse.ArgumentParser(description="按 writing_budget.json 检查章节篇幅")
    parser.add_argument(
        "--budget-file",
        type=Path,
        default=Path(
            "/mnt/user-data/workspace/patent_navigation/writing_budget.json"
        ),
    )
    parser.add_argument(
        "--chapter",
        type=int,
        help="只检查指定章节；省略时检查全部章节",
    )
    parser.add_argument(
        "--build-root",
        type=Path,
        default=Path("/mnt/user-data/workspace/patent_navigation"),
        help="构建目录；用于将 /mnt/user-data 虚拟绝对路径映射到宿主绝对路径",
    )
    args = parser.parse_args()

    if not args.budget_file.is_file():
        print(f"ERROR 预算文件不存在：{args.budget_file}", file=sys.stderr)
        return 1
    budget = json.loads(args.budget_file.read_text(encoding="utf-8-sig"))
    errors: list[str] = []
    target_min = budget.get("target_cjk_min")
    target_max = budget.get("target_cjk_max")
    ratio = budget.get("acceptance_ratio")
    floor = budget.get("acceptance_floor_cjk")
    if not positive_int(target_min):
        errors.append("target_cjk_min 必须是正整数")
        target_min = 0
    if not positive_int(target_max) or target_max < target_min:
        errors.append("target_cjk_max 必须是正整数且不小于 target_cjk_min")
    if ratio != 0.6:
        errors.append("acceptance_ratio 必须为 0.6")
    expected_floor = math.ceil(target_min * 0.6)
    if floor != expected_floor:
        errors.append(
            f"acceptance_floor_cjk 应为 {expected_floor}，实际为 {floor!r}"
        )

    chapters = budget.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        print("ERROR chapters 必须是非空数组", file=sys.stderr)
        return 1

    if args.chapter is not None and not any(
        isinstance(item, dict) and item.get("chapter") == args.chapter
        for item in chapters
    ):
        print(f"ERROR 预算中没有第 {args.chapter} 章", file=sys.stderr)
        return 1

    sum_target_min = 0
    sum_floor = 0
    actual_total = 0
    for item in chapters:
        if not isinstance(item, dict):
            errors.append("chapters 中存在非对象条目")
            continue
        chapter = item.get("chapter")
        body_file = item.get("body_file")
        body_target_min = item.get("body_target_min_cjk")
        body_target_max = item.get("body_target_max_cjk")
        body_floor = item.get("body_floor_cjk")
        if not positive_int(chapter):
            errors.append(f"非法 chapter：{chapter!r}")
            continue
        if not positive_int(body_target_min) or not positive_int(body_target_max):
            errors.append(f"第 {chapter} 章正文字数目标无效")
            continue
        expected_body_floor = math.ceil(body_target_min * 0.6)
        if body_floor != expected_body_floor:
            errors.append(
                f"第 {chapter} 章 body_floor_cjk 应为 {expected_body_floor}"
            )
            continue
        sum_target_min += body_target_min
        sum_floor += body_floor
        if args.chapter is not None and chapter != args.chapter:
            continue
        if not isinstance(body_file, str) or not Path(body_file).is_absolute():
            errors.append(f"第 {chapter} 章 body_file 必须是绝对路径")
            continue
        if body_file.startswith("/mnt/user-data/"):
            body_path = (
                args.build_root.resolve().parent.parent
                / body_file.removeprefix("/mnt/user-data/")
            ).resolve()
        else:
            body_path = Path(body_file)
        if not body_path.is_file():
            errors.append(
                f"第 {chapter} 章正文不存在，须补写到 {body_file}"
            )
            continue
        actual = cjk_count(body_path)
        actual_total += actual
        if actual < body_floor:
            errors.append(
                f"第 {chapter} 章正文 {actual} 字，低于门槛 {body_floor}；"
                f"还必须补写至少 {body_floor - actual} 字"
            )

    if args.chapter is None:
        if sum_target_min < target_min:
            errors.append(
                f"各章目标下限合计 {sum_target_min}，低于报告目标 {target_min}"
            )
        if sum_floor < expected_floor:
            errors.append(
                f"各章门槛合计 {sum_floor}，低于报告下限 {expected_floor}"
            )
        if actual_total < expected_floor:
            errors.append(
                f"正文合计 {actual_total} 字，低于报告下限 {expected_floor}"
            )

    if errors:
        for error in errors:
            print(f"ERROR {error}")
        print(f"预算校验失败：{len(errors)} 个错误")
        return 1
    print("预算校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

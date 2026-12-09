#!/usr/bin/env python3
"""Render the single canonical Markdown block for one chart from the manifest."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHART_ID_RE = re.compile(r"^fig_(\d+)_(\d+)$")
CHART_NUMBER_RE = re.compile(r"^图(\d+)-(\d+)$")
CHART_PREFIX = "/mnt/user-data/workspace/patent_navigation/assets/charts/"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="从 report_manifest.json 生成唯一图表引用块"
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(
            "/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json"
        ),
    )
    parser.add_argument("--chart-id", required=True)
    parser.add_argument(
        "--output",
        type=Path,
        help="可选；省略时输出到标准输出",
    )
    args = parser.parse_args()

    if not args.manifest.is_file():
        print(f"ERROR manifest 不存在：{args.manifest}", file=sys.stderr)
        return 1
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR manifest 无法读取：{error}", file=sys.stderr)
        return 1
    figures = manifest.get("figures")
    if not isinstance(figures, list):
        print("ERROR manifest.figures 必须是数组", file=sys.stderr)
        return 1
    matches = [
        figure
        for figure in figures
        if isinstance(figure, dict) and figure.get("id") == args.chart_id
    ]
    if len(matches) != 1:
        print(
            f"ERROR chart id {args.chart_id!r} 必须且只能登记一次",
            file=sys.stderr,
        )
        return 1
    figure = matches[0]
    chart_id = figure.get("id")
    number = figure.get("number")
    title = figure.get("title")
    image = figure.get("image")
    data_source = figure.get("data_source")
    id_match = CHART_ID_RE.fullmatch(str(chart_id))
    number_match = CHART_NUMBER_RE.fullmatch(str(number))
    if id_match is None or number_match is None:
        print("ERROR id/number 格式不合规", file=sys.stderr)
        return 1
    if tuple(id_match.groups()) != tuple(number_match.groups()):
        print("ERROR id 与 number 的章节号/序号不一致", file=sys.stderr)
        return 1
    if not isinstance(title, str) or not title.strip():
        print("ERROR manifest 缺少 title", file=sys.stderr)
        return 1
    if not isinstance(data_source, str) or not data_source.strip():
        print("ERROR manifest 缺少 data_source", file=sys.stderr)
        return 1
    if not isinstance(image, str) or not Path(image).is_absolute():
        print("ERROR image 必须是绝对路径", file=sys.stderr)
        return 1
    if not image.startswith(CHART_PREFIX):
        print(f"ERROR image 必须位于 {CHART_PREFIX}", file=sys.stderr)
        return 1
    block = (
        f"![]({image})\n\n"
        f"*{number} {title.strip()}. 数据来源：{data_source.strip()}*"
    )
    if args.output:
        args.output.write_text(block + "\n", encoding="utf-8")
    else:
        print(block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Render a structured industry-chain fishbone from report JSON."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

STATUS_COLORS = {
    "normal": ("#DCEAF7", "#245A8D"),
    "strength": ("#DDEEDC", "#2F6B3B"),
    "gap": ("#FFF0D5", "#B7791F"),
    "bottleneck": ("#FBE1DE", "#B42318"),
}
STATUS_LABELS = {
    "normal": "一般节点",
    "strength": "优势环节",
    "gap": "短板/空白",
    "bottleneck": "关键卡点",
}


def _shorten(text: object, limit: int) -> str:
    value = " ".join(str(text or "").split())
    return value if len(value) <= limit else f"{value[: limit - 1]}…"


def _validate(data: dict) -> None:
    if data.get("chart_type") != "fishbone":
        raise ValueError("chart_type 必须为 fishbone")
    for key in ("chart_id", "title", "data_source", "data_cutoff"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"{key} 不能为空")
    source_ids = data.get("source_ids")
    if (
        not isinstance(source_ids, list)
        or not source_ids
        or not all(isinstance(item, str) and item.strip() for item in source_ids)
    ):
        raise ValueError("source_ids 必须是非空字符串数组")
    categories = data.get("categories")
    if not isinstance(categories, list) or len(categories) < 3:
        raise ValueError("鱼骨图至少需要 3 个类别")
    if len(categories) > 8:
        raise ValueError("鱼骨图类别过多，最多 8 个")
    for index, category in enumerate(categories, start=1):
        if not isinstance(category, dict) or not category.get("name"):
            raise ValueError(f"categories[{index}] 缺少 name")
        side = category.get("side")
        if side not in {"top", "bottom"}:
            raise ValueError(f"categories[{index}].side 必须为 top 或 bottom")
        items = category.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError(f"categories[{index}].items 不能为空")
        if len(items) > 4:
            raise ValueError(
                f"categories[{index}].items 超过 4 个，请拆分该类别以保证可读性"
            )
    if not isinstance(data.get("head"), dict) or not data["head"].get("name"):
        raise ValueError("head.name 不能为空")


def render_fishbone(data: dict, output: Path) -> Path:
    """Render one fishbone chart and return its output path."""
    _validate(data)
    cjk_font = "DejaVu Sans"
    font_candidates = [
        os.environ.get("PATENT_REPORT_CJK_FONT", ""),
        "/mnt/user-data/workspace/patent_navigation/assets/fonts/NotoSansCJKsc-Regular.otf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    for font_path in font_candidates:
        if not font_path:
            continue
        path = Path(font_path)
        if not path.is_file():
            continue
        try:
            font_manager.fontManager.addfont(str(path))
            cjk_font = font_manager.FontProperties(fname=str(path)).get_name()
            break
        except OSError:
            continue
    plt.rcParams["font.sans-serif"] = [
        cjk_font,
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "WenQuanYi Zen Hei",
        "SimHei",
        "Droid Sans Fallback",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False

    top = [category for category in data["categories"] if category["side"] == "top"]
    bottom = [
        category for category in data["categories"] if category["side"] == "bottom"
    ]
    slots = max(len(top), len(bottom), 1)
    positions = [42 + index * (50 / max(slots - 1, 1)) for index in range(slots)]

    fig, ax = plt.subplots(figsize=(14.4, 8.4), dpi=180)
    ax.set_xlim(0, 144)
    ax.set_ylim(0, 82)
    ax.axis("off")

    spine_color = "#173F6B"
    ax.add_patch(
        FancyArrowPatch(
            (7, 40),
            (121, 40),
            arrowstyle="-|>",
            mutation_scale=22,
            linewidth=3.6,
            color=spine_color,
        )
    )

    head = FancyBboxPatch(
        (120, 29),
        18,
        22,
        boxstyle="round,pad=0.8,rounding_size=2.4",
        facecolor="#8C1D18",
        edgecolor="#5B110D",
        linewidth=2,
    )
    ax.add_patch(head)
    head_lines = [_shorten(data["head"].get("name"), 12)]
    if data["head"].get("detail"):
        head_lines.append(_shorten(data["head"].get("detail"), 18))
    ax.text(
        129,
        40,
        "\n".join(head_lines),
        ha="center",
        va="center",
        fontsize=11,
        color="white",
        fontweight="bold",
        linespacing=1.45,
    )

    ax.text(
        72,
        79,
        _shorten(data.get("title", "产业链结构与技术支撑"), 34),
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=spine_color,
    )

    used_statuses: set[str] = set()

    def draw_category(category: dict, x0: float, side: str) -> None:
        direction = 1 if side == "top" else -1
        outer_x = x0 - 14
        outer_y = 40 + direction * 25
        ax.plot(
            [x0, outer_x],
            [40, outer_y],
            color="#4F5F70",
            linewidth=2.1,
            solid_capstyle="round",
            zorder=2,
        )
        category_box = FancyBboxPatch(
            (outer_x - 11, outer_y - 2.8),
            22,
            5.6,
            boxstyle="round,pad=0.3,rounding_size=1.2",
            facecolor="#EDF2F7",
            edgecolor="#4F5F70",
            linewidth=1.2,
            zorder=4,
        )
        ax.add_patch(category_box)
        ax.text(
            outer_x,
            outer_y,
            _shorten(category["name"], 12),
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color="#243746",
            zorder=5,
        )

        items = category["items"][:4]
        for index, item in enumerate(items):
            fraction = 0.22 + index * (0.58 / max(len(items) - 1, 1))
            point_x = x0 + (outer_x - x0) * fraction
            point_y = 40 + direction * 25 * fraction
            status = str(item.get("status", "normal")).lower()
            if status not in STATUS_COLORS:
                status = "normal"
            used_statuses.add(status)
            facecolor, edgecolor = STATUS_COLORS[status]
            branch_length = 10.5
            branch_x = point_x - branch_length
            ax.plot(
                [point_x, branch_x],
                [point_y, point_y],
                color=edgecolor,
                linewidth=1.35,
                zorder=3,
            )
            box_width = 18.5
            box_height = 5.2 if item.get("detail") else 3.8
            box = FancyBboxPatch(
                (branch_x - box_width, point_y - box_height / 2),
                box_width,
                box_height,
                boxstyle="round,pad=0.25,rounding_size=0.9",
                facecolor=facecolor,
                edgecolor=edgecolor,
                linewidth=1.15,
                zorder=4,
            )
            ax.add_patch(box)
            lines = [_shorten(item.get("name"), 14)]
            if item.get("detail"):
                lines.append(_shorten(item["detail"], 22))
            ax.text(
                branch_x - box_width + 0.8,
                point_y,
                "\n".join(lines),
                ha="left",
                va="center",
                fontsize=7.8 if len(lines) > 1 else 8.3,
                color=edgecolor,
                linespacing=1.22,
                zorder=5,
            )

    for index, category in enumerate(top):
        draw_category(category, positions[index], "top")
    for index, category in enumerate(bottom):
        draw_category(category, positions[index], "bottom")

    if used_statuses:
        legend_x = 10
        for status in ("strength", "gap", "bottleneck", "normal"):
            if status not in used_statuses:
                continue
            facecolor, edgecolor = STATUS_COLORS[status]
            legend_box = FancyBboxPatch(
                (legend_x, 2.4),
                2.4,
                1.8,
                facecolor=facecolor,
                edgecolor=edgecolor,
                linewidth=1,
            )
            ax.add_patch(legend_box)
            ax.text(
                legend_x + 3.1,
                3.3,
                STATUS_LABELS[status],
                ha="left",
                va="center",
                fontsize=8.2,
                color="#344054",
            )
            legend_x += 24

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="根据结构化 JSON 绘制鱼骨图")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("鱼骨图 JSON 顶层必须是对象")
        render_fishbone(data, args.output)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 1
    print(f"已生成：{args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

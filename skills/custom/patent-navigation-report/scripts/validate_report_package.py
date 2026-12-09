#!/usr/bin/env python3
"""Validate patent-report structure, evidence, charts, and prose boundaries."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from search_strategy_io import (
    PATENT_HEADERS,
    PATENT_SHEET,
    STRATEGY_HEADERS,
    STRATEGY_SHEET,
    load_ledger,
    read_workbook,
    validate_ledger,
)

REQUIRED_FILES = {
    "report.md",
    "abstract.md",
    "refs.md",
    "search_strategy.xlsx",
}
REQUIRED_BUILD_DIRS = (
    "parts",
    "assets",
    "assets/charts",
    "assets/data",
    "merged",
    "final",
)
REQUIRED_MERGED_FILES = (
    "abstracts.md",
    "body.md",
    "references.md",
)
SEARCH_LOG_FILE = "search_log.json"
CHECK_ITEMS = (
    "构建目录、过程和资源目录",
    "parts 章节正文、参考文献、摘要三件套及连续编号",
    "final 和 outputs 必需交付文件",
    "报告标题、摘要、章节和参考文献基础格式",
    "章节预算、正文和摘要篇幅",
    "正文无内联引用、无方法说明或提示词痕迹",
    "结构化检索台账、分章检索覆盖和专利清单",
    "图片绝对路径、单一题注和 manifest 单一配置",
    "manifest 绝对路径、JSON 元数据和可追溯来源",
    "search_strategy.xlsx 双工作表及内容一致性",
)
PART_BODY_RE = re.compile(r"^part_(\d{2})_chapter(\d{2})\.md$")
PART_REFS_RE = re.compile(r"^part_(\d{2})_chapter(\d{2})_refs\.md$")
PART_ABSTRACT_RE = re.compile(r"^part_(\d{2})_chapter(\d{2})_abstract\.md$")
CHAPTER_RE = re.compile(r"^# 第[一二三四五六七八九十百\d]+章[^\n]*$", re.MULTILINE)
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
IMAGE_LINE_RE = re.compile(r"^\s*!\[([^\]]*)\]\(([^)]+)\)\s*$")
CAPTION_RE = re.compile(r"^\*图(\d+)-(\d+)\s+(.+?)\.\s*数据来源[：:]\s*(.+?)\*$")
CITATION_RE = re.compile(r"\[citation:([^\]]+)\]\(([^)\s]+)\)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)")
BARE_URL_RE = re.compile(r"https?://\S+")
FOOTNOTE_RE = re.compile(r"\[\d+\]")
REFERENCE_RE = re.compile(r"^(\d+)\.\s+\[[^\]]+\]\(([^)\s]+)\)\s*$")
CJK_RE = re.compile(r"[\u3400-\u9fff]")
ASSET_CHART_PREFIX = "/mnt/user-data/workspace/patent_navigation/assets/charts/"
ASSET_DATA_PREFIX = "/mnt/user-data/workspace/patent_navigation/assets/data/"
PROCESS_TEXT_PATTERNS = (
    re.compile(
        r"(?:撰写要求|使用说明|输出范式|格式规范检查|评估结果|检查清单)\s*[：:]"
    ),
    re.compile(r"(?:本技能|本模板|本协议|本验收器|验收脚本|校验器|合并协议)"),
    re.compile(r"(?:生成步骤|操作步骤|报告生成说明|过程文件|中间产物|交付目录)"),
    re.compile(r"(?:报告结构与使用说明|导航成果与交付物|阅读指引|阅读路径)"),
    re.compile(r"(?:深度分析看|值得深入分析)"),
    re.compile(r"^\s*(?:\*\*)?输出(?:\*\*)?\s*[：:]"),
    re.compile(r"默认必备图（无数据支撑时方可省略）"),
    re.compile(r"本报告共\d+章|配套文件|交付成果包|1\+5.{0,10}成果包|约\d+小时"),
    re.compile(r"全文共[一二三四五六七八九十百\d]+章|附\d+幅(?:专题)?图"),
    re.compile(r"检索式Q\d|数据检索式A\d"),
    re.compile(r"报告结构上|数据口径与局限性|检索策略表文件|完整检索策略"),
    re.compile(r"\bpresent_files\b"),
    re.compile(r"/mnt/user-data/(?:workspace|outputs)/"),
    re.compile(r"[\w-]+\.py\b"),
    re.compile(r"\b(?:search_strategy|report_manifest)\.(?:md|xlsx|json)\b"),
    re.compile(r"(?:由|通过).{0,12}(?:脚本|工具|模型).{0,20}(?:生成|撰写|转换)"),
    re.compile(r"(?:生成|撰写|转换)(?:本报告|该报告)"),
)
META_DISCOURSE_PATTERNS = (
    re.compile(
        r"(?:按照|依照|遵照|依据|根据|基于).{0,16}"
        r"(?:《[^》]+》|国标|国家标准|GB/T\s*\d+)"
        r".{0,20}(?:要求|规定|框架|模型|依据)"
    ),
    re.compile(
        r"(?:本章|本报告).{0,12}(?:采用|遵循|基于).{0,20}"
        r"(?:分析框架|评估模型|模型要求|方法论|四级递进|三维分析)"
    ),
    re.compile(
        r"(?:从|基于).{0,24}(?:分析框架|方法论|国标依据|四级框架)"
        r".{0,12}(?:看|展开|分析)"
    ),
    re.compile(r"四级(?:区域|地理)?(?:分析)?框架的?(?:国标)?依据"),
    re.compile(r"(?:三|四)张地图的叠加|逻辑链条|递进链条"),
    re.compile(
        r"(?:本报告|本文|本章)(?:严格)?(?:遵循|依据).{0,20}(?:国家标准|专利导航指南)"
    ),
)


def cjk_count(text: str) -> int:
    return len(CJK_RE.findall(text))


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def abstract_body(text: str) -> str:
    parts = re.split(r"^# 摘要\s*$", text, maxsplit=1, flags=re.MULTILINE)
    return parts[1] if len(parts) == 2 else text


def prose_policy_errors(text: str, label: str) -> list[str]:
    """Return errors for model-facing prose that must not enter the report."""
    errors: list[str] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        citations = list(CITATION_RE.finditer(line))
        for match in citations:
            errors.append(
                f"{label} 第 {line_number} 行不得包含正文内联引用：{match.group(0)!r}"
            )
        if citations:
            line = CITATION_RE.sub("", line)
        for match in LINK_RE.finditer(line):
            errors.append(
                f"{label} 第 {line_number} 行不得包含正文引用链接：{match.group(0)!r}"
            )
        for match in BARE_URL_RE.finditer(line):
            errors.append(
                f"{label} 第 {line_number} 行不得包含正文 URL：{match.group(0)!r}"
            )
        for match in FOOTNOTE_RE.finditer(line):
            errors.append(
                f"{label} 第 {line_number} 行不得包含脚注式引用：{match.group(0)!r}"
            )
        seen: set[tuple[str, str]] = set()
        for pattern in (*PROCESS_TEXT_PATTERNS, *META_DISCOURSE_PATTERNS):
            match = pattern.search(line)
            if match is None:
                continue
            marker = (pattern.pattern, match.group(0))
            if marker in seen:
                continue
            seen.add(marker)
            errors.append(
                f"{label} 第 {line_number} 行含过程内容、方法说明或提示词痕迹："
                f"{match.group(0)!r}"
            )
    return errors


def resolve_reference_path(
    raw_path: str,
    base: Path,
    user_data_root: Path,
) -> Path:
    value = raw_path.strip().strip("<>")
    if value.startswith("/mnt/user-data/"):
        return user_data_root / value.removeprefix("/mnt/user-data/")
    path = Path(value)
    return path if path.is_absolute() else base / path


class Validator:
    def __init__(
        self,
        build_root: Path,
        outputs_root: Path | None,
        budget_file: Path,
        min_cjk: int,
    ) -> None:
        self.root = build_root.resolve()
        self.final = self.root / "final"
        self.user_data_root = self.root.parent.parent
        self.outputs_root = outputs_root.resolve() if outputs_root else None
        self.budget_file = budget_file.resolve()
        self.min_cjk = min_cjk
        self.errors: list[str] = []
        self.report_images: list[Path] = []
        self.image_captions: list[dict[str, object]] = []
        self.body_paths: dict[int, Path] = {}
        self.refs_paths: dict[int, Path] = {}
        self.abstract_paths: dict[int, Path] = {}
        self.budget: dict[str, object] = {}
        self.search_ledger: dict[str, object] = {}
        self.search_ids: set[str] = set()
        self.search_used_for: dict[str, set[str]] = {}
        self.search_kind: dict[str, str] = {}

    def error(self, message: str) -> None:
        self.errors.append(message)

    def require_file(self, path: Path, label: str) -> str:
        if not path.is_file():
            self.error(f"{label}不存在：{path}")
            return ""
        if path.stat().st_size == 0:
            self.error(f"{label}为空：{path}")
            return ""
        try:
            return path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            self.error(f"{label}不是有效 UTF-8：{path}")
            return ""

    def validate_parts(self) -> None:
        parts_dir = self.root / "parts"
        if not parts_dir.is_dir():
            return
        files = {path.name: path for path in parts_dir.iterdir() if path.is_file()}
        bodies: dict[int, re.Match[str]] = {}
        refs: set[int] = set()
        abstracts: set[int] = set()
        self.body_paths = {}
        self.refs_paths = {}
        self.abstract_paths = {}

        for filename, path in files.items():
            if body_match := PART_BODY_RE.fullmatch(filename):
                number = int(body_match.group(2))
                if int(body_match.group(1)) != number:
                    self.error(f"parts 编号不一致：{filename}")
                bodies[number] = body_match
                self.body_paths[number] = path
            elif refs_match := PART_REFS_RE.fullmatch(filename):
                number = int(refs_match.group(2))
                if int(refs_match.group(1)) != number:
                    self.error(f"parts 编号不一致：{filename}")
                refs.add(number)
                self.refs_paths[number] = path
            elif abstract_match := PART_ABSTRACT_RE.fullmatch(filename):
                number = int(abstract_match.group(2))
                if int(abstract_match.group(1)) != number:
                    self.error(f"parts 编号不一致：{filename}")
                abstracts.add(number)
                self.abstract_paths[number] = path
            else:
                self.error(f"parts 文件命名不符合规范：{filename}")
            if path.stat().st_size == 0:
                self.error(f"parts 文件为空：{filename}")

        if not bodies:
            self.error("parts 中未找到 part_XX_chapterXX.md")
            return
        numbers = sorted(bodies)
        expected = list(range(1, numbers[-1] + 1))
        if numbers != expected:
            self.error(f"parts 章节编号不连续：实际 {numbers}，期望 {expected}")

        for number in numbers:
            for suffix, kind in (
                (".md", "正文"),
                ("_refs.md", "参考文献"),
                ("_abstract.md", "摘要"),
            ):
                filename = f"part_{number:02d}_chapter{number:02d}{suffix}"
                path = files.get(filename)
                if path is None:
                    self.error(f"parts 缺少章节{kind}：{filename}")
                elif path.stat().st_size == 0:
                    self.error(f"parts 章节{kind}为空：{filename}")
        for number in sorted(refs - set(numbers)):
            self.error(f"parts 第 {number} 章参考文献缺少对应正文")
        for number in sorted(abstracts - set(numbers)):
            self.error(f"parts 第 {number} 章摘要缺少对应正文")

    def load_search_ledger(self) -> None:
        path = self.root / SEARCH_LOG_FILE
        if not path.is_file() or path.stat().st_size == 0:
            self.error(f"缺少结构化检索台账：{path}")
            return
        try:
            ledger = load_ledger(path)
        except ValueError as error:
            self.error(str(error))
            return
        self.search_ledger = ledger
        self.errors.extend(
            validate_ledger(
                ledger,
                expected_chapters=set(self.body_paths),
            )
        )
        searches = ledger.get("searches", [])
        if isinstance(searches, list):
            for search in searches:
                if not isinstance(search, dict):
                    continue
                search_id = search.get("id")
                used_for = search.get("used_for")
                if isinstance(search_id, str) and isinstance(used_for, list):
                    self.search_ids.add(search_id)
                    self.search_used_for[search_id] = {
                        item for item in used_for if isinstance(item, str)
                    }
                    self.search_kind[search_id] = str(search.get("kind", ""))

    def validate_report(self, report: str) -> None:
        if not report:
            return
        nonempty = [line.strip() for line in report.splitlines() if line.strip()]
        if len(nonempty) < 4:
            self.error("report.md 内容过短，缺少标题、摘要、正文或参考文献")
            return
        if not nonempty[0].startswith("# "):
            self.error("report.md 第一个非空行必须是报告标题")
        if nonempty[1] != "# 摘要":
            self.error("报告标题后的第二个非空行必须是“# 摘要”")
        if not CHAPTER_RE.search(report):
            self.error("report.md 未发现一级章节标题")
        if len(re.findall(r"^# 摘要\s*$", report, re.MULTILINE)) != 1:
            self.error("report.md 必须且只能有一个“# 摘要”")
        if len(re.findall(r"^# 参考文献\s*$", report, re.MULTILINE)) != 1:
            self.error("report.md 必须且只能有一个“# 参考文献”")
        if re.search(r"^# 目录\s*$", report, re.MULTILINE) or "[[_TOC_]]" in report:
            self.error("Markdown 报告不得手写目录")
        if re.search(r"^####+\s+", report, re.MULTILINE):
            self.error("report.md 不得使用四级及更深标题")

        report_lines = report.splitlines()
        for index, line in enumerate(report_lines):
            if (
                re.match(r"^# 第[一二三四五六七八九十百\d]+章", line)
                and index > 0
                and report_lines[index - 1].strip()
            ):
                self.error(f"report.md 第 {index + 1} 行章节标题前缺少空行")

        prose = report.split("\n# 参考文献", 1)[0]
        prose = IMAGE_RE.sub("[图片]", prose)
        self.errors.extend(prose_policy_errors(prose, "report.md"))

        self.report_images = []
        self.image_captions = []
        figure_numbers: dict[int, list[int]] = {}
        report_lines = report.splitlines()
        for index, line in enumerate(report_lines):
            image_match = IMAGE_LINE_RE.fullmatch(line)
            if image_match is None:
                continue
            alt = image_match.group(1)
            raw_path = image_match.group(2).strip().strip("<>")
            if alt.strip():
                self.error(
                    f"report.md 第 {index + 1} 行图片 alt 必须留空；"
                    "图号、标题和数据来源只写在图片下方的唯一题注中"
                )
            if not Path(raw_path).is_absolute():
                self.error(
                    f"report.md 第 {index + 1} 行图片路径不是绝对路径：{raw_path}"
                )
                continue
            if not raw_path.startswith(ASSET_CHART_PREFIX):
                self.error(
                    f"report.md 第 {index + 1} 行图片路径必须位于 "
                    f"{ASSET_CHART_PREFIX}：{raw_path}"
                )
                continue
            path = resolve_reference_path(
                raw_path, self.root, self.user_data_root
            ).resolve()
            self.report_images.append(path)
            if not path.is_file() or path.stat().st_size == 0:
                self.error(f"正文图片不存在或为空：{path}")

            caption_index = index + 1
            while (
                caption_index < len(report_lines)
                and not report_lines[caption_index].strip()
            ):
                caption_index += 1
            caption_line = (
                report_lines[caption_index].strip()
                if caption_index < len(report_lines)
                else ""
            )
            caption_match = CAPTION_RE.fullmatch(caption_line)
            if caption_match is None:
                self.error(
                    f"report.md 第 {index + 1} 行图片下方必须紧跟唯一题注，"
                    "格式为“*图X-X 标题. 数据来源：来源*”"
                )
                continue
            chapter = int(caption_match.group(1))
            number = int(caption_match.group(2))
            title = caption_match.group(3).strip()
            data_source = caption_match.group(4).strip()
            figure_numbers.setdefault(chapter, []).append(number)
            self.image_captions.append(
                {
                    "path": raw_path,
                    "chapter": chapter,
                    "number": f"图{chapter}-{number}",
                    "title": title,
                    "data_source": data_source,
                }
            )

        for chapter, numbers in figure_numbers.items():
            if numbers != sorted(numbers):
                self.error(f"第 {chapter} 章图表编号顺序倒置：{numbers}")
            if len(numbers) != len(set(numbers)):
                self.error(f"第 {chapter} 章存在重复图表编号")

    def validate_abstract(self, abstract: str) -> None:
        if not abstract:
            return
        nonempty = [line.strip() for line in abstract.splitlines() if line.strip()]
        if len(nonempty) < 3 or not nonempty[0].startswith("# "):
            self.error("abstract.md 缺少报告标题或摘要正文")
        elif nonempty[1] != "# 摘要":
            self.error("abstract.md 的第二个非空行必须是“# 摘要”")
        self.errors.extend(prose_policy_errors(abstract, "abstract.md"))

    def parse_reference_targets(
        self,
        refs: str,
        label: str,
        *,
        require_heading: bool,
    ) -> set[str]:
        targets: set[str] = set()
        if not refs:
            return targets
        lines = [line.strip() for line in refs.splitlines() if line.strip()]
        if require_heading:
            if not lines or lines[0] != "# 参考文献":
                self.error(f"{label} 首行必须是“# 参考文献”")
                return targets
            lines = lines[1:]
        if not lines or not re.match(r"^1\.\s+\S", lines[0]):
            self.error(f"{label} 必须从“1. [文献](绝对URL或绝对文件路径)”开始编号")
            return targets
        expected = 1
        for line in lines:
            match = re.match(r"^(\d+)\.\s+", line)
            if not match:
                self.error(f"{label} 非编号文献行：{line[:40]}")
                continue
            number = int(match.group(1))
            if number != expected:
                self.error(f"{label} 编号不连续：期望 {expected}.，实际 {number}.")
            expected = number + 1
            reference_match = REFERENCE_RE.fullmatch(line)
            if reference_match is None:
                self.error(
                    f"{label} 第 {number} 条必须写成 “N. [文献名称](URL或绝对文件路径)”"
                )
                continue
            target = reference_match.group(2)
            if not (
                target.startswith(("http://", "https://")) or Path(target).is_absolute()
            ):
                self.error(
                    f"{label} 第 {number} 条引用目标必须是URL或绝对路径：{target}"
                )
            if target in targets:
                self.error(f"{label} 存在重复引用目标：{target}")
            targets.add(target)
        return targets

    def validate_references(self, report: str, report_refs: str) -> None:
        """References are a standalone source list; body links are forbidden."""
        chapter_targets: set[str] = set()
        for number, body_path in sorted(self.body_paths.items()):
            body = self.require_file(body_path, f"parts 第{number}章正文")
            self.errors.extend(
                prose_policy_errors(
                    IMAGE_RE.sub("[图片]", body),
                    f"parts 第{number}章正文",
                )
            )
            refs_path = self.refs_paths.get(number)
            if refs_path is None:
                continue
            chapter_refs = self.require_file(refs_path, f"parts 第{number}章参考文献")
            chapter_targets.update(
                self.parse_reference_targets(
                    chapter_refs,
                    f"第 {number} 章参考文献",
                    require_heading=False,
                )
            )

        final_targets = self.parse_reference_targets(
            report_refs,
            "refs.md",
            require_heading=True,
        )
        report_reference_text = report.split("\n# 参考文献", 1)[-1]
        if not report_reference_text.startswith("# 参考文献"):
            report_reference_text = f"# 参考文献\n{report_reference_text}"
        embedded_targets = self.parse_reference_targets(
            report_reference_text,
            "report.md 参考文献",
            require_heading=True,
        )
        if embedded_targets != final_targets:
            self.error(
                "report.md 内嵌参考文献与 final/refs.md 不一致："
                f"report={sorted(embedded_targets)}，refs={sorted(final_targets)}"
            )
        if chapter_targets != final_targets:
            self.error(
                "各章参考文献并集与 final/refs.md 不一致："
                f"chapters={sorted(chapter_targets)}，refs={sorted(final_targets)}"
            )

    def validate_figure_data(self) -> None:
        data_root = (self.root / "assets/data").resolve()
        if data_root.is_dir() and list(data_root.glob("*.csv")):
            self.error("绘图数据不允许 CSV，请使用 JSON")
        if not self.report_images:
            return
        manifest_path = data_root / "report_manifest.json"
        if not manifest_path.is_file():
            self.error("report.md 含图片，但缺少 report_manifest.json")
            return
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as error:
            self.error(f"report_manifest.json 无法读取：{error}")
            return
        figures = manifest.get("figures", [])
        if not isinstance(figures, list) or not figures:
            self.error("report_manifest.json 的 figures 必须是非空列表")
            return
        manifest_by_image: dict[str, dict[str, object]] = {}
        for figure in figures:
            if not isinstance(figure, dict):
                self.error("report_manifest.json 存在非对象图表条目")
                continue
            chart_id = figure.get("id")
            number = figure.get("number")
            title = figure.get("title")
            data_source = figure.get("data_source")
            if not isinstance(chart_id, str) or not re.fullmatch(
                r"fig_\d+_\d+", chart_id
            ):
                self.error(f"manifest 图表 id 不合规：{chart_id!r}")
            if not isinstance(number, str) or not re.fullmatch(r"图\d+-\d+", number):
                self.error(f"manifest 图表 number 不合规：{number!r}")
            if not isinstance(title, str) or not title.strip():
                self.error(f"manifest 图表 {chart_id!r} 缺少 title")
            if not isinstance(data_source, str) or not data_source.strip():
                self.error(f"manifest 图表 {chart_id!r} 缺少 data_source")
            image = figure.get("image")
            data_file = figure.get("data_file")
            if not image:
                self.error("manifest 图表条目缺少 image")
            else:
                image_text = str(image)
                if not Path(image_text).is_absolute():
                    self.error(f"manifest 图片路径必须是绝对路径：{image_text}")
                if not image_text.startswith(ASSET_CHART_PREFIX):
                    self.error(
                        f"manifest 图片路径必须位于 {ASSET_CHART_PREFIX}：{image_text}"
                    )
                if image_text in manifest_by_image:
                    self.error(f"manifest 图片重复登记：{image_text}")
                manifest_by_image[image_text] = figure
                path = resolve_reference_path(
                    image_text, self.root, self.user_data_root
                ).resolve()
                if not path.is_file() or path.stat().st_size == 0:
                    self.error(f"manifest 图片不存在或为空：{path}")
            if not data_file:
                self.error("manifest 图表条目缺少 data_file")
            else:
                data_text = str(data_file)
                if not Path(data_text).is_absolute():
                    self.error(f"manifest 数据路径必须是绝对路径：{data_text}")
                if not data_text.startswith(ASSET_DATA_PREFIX):
                    self.error(
                        f"manifest 数据路径必须位于 {ASSET_DATA_PREFIX}：{data_text}"
                    )
                path = resolve_reference_path(
                    data_text, self.root, self.user_data_root
                ).resolve()
                if not path.is_file() or path.stat().st_size == 0:
                    self.error(f"manifest 数据文件不存在或为空：{path}")
                elif path.suffix.lower() != ".json":
                    self.error(f"manifest 数据文件必须为 JSON：{path}")
                else:
                    try:
                        chart_data = json.loads(path.read_text(encoding="utf-8-sig"))
                    except (OSError, json.JSONDecodeError) as error:
                        self.error(f"manifest JSON 无法读取：{error}")
                    else:
                        self.validate_chart_data(figure, chart_data)

        for raw_image, figure in manifest_by_image.items():
            if (
                resolve_reference_path(
                    raw_image, self.root, self.user_data_root
                ).resolve()
                not in self.report_images
            ):
                self.error(f"manifest 登记了正文未引用的图片：{raw_image}")

        for caption in self.image_captions:
            raw_image = str(caption["path"])
            figure = manifest_by_image.get(raw_image)
            if figure is None:
                self.error(f"正文图片未在 manifest 中登记：{raw_image}")
                continue
            if figure.get("number") != caption["number"]:
                self.error(
                    f"图片题注编号与 manifest 不一致："
                    f"{caption['number']} != {figure.get('number')}"
                )
            if figure.get("title") != caption["title"]:
                self.error(
                    f"图片题注标题与 manifest 不一致："
                    f"{caption['title']} != {figure.get('title')}"
                )
            if figure.get("data_source") != caption["data_source"]:
                self.error(
                    f"图片题注数据来源与 manifest 不一致："
                    f"{caption['data_source']} != {figure.get('data_source')}"
                )

    def validate_chart_data(
        self, figure: dict[str, object], chart_data: object
    ) -> None:
        chart_id = figure.get("id")
        if not isinstance(chart_data, dict):
            self.error(f"图表 {chart_id!r} 的 JSON 顶层必须是对象")
            return
        if chart_data.get("chart_id") != chart_id:
            self.error(
                f"图表 {chart_id!r} 的 JSON chart_id 不匹配："
                f"{chart_data.get('chart_id')!r}"
            )
        chart_type = chart_data.get("chart_type")
        if not isinstance(chart_type, str) or not chart_type.strip():
            self.error(f"图表 {chart_id!r} 的 JSON 缺少 chart_type")
        if chart_data.get("data_source") != figure.get("data_source"):
            self.error(f"图表 {chart_id!r} 的 JSON 与 manifest data_source 不一致")
        data_source = str(chart_data.get("data_source", ""))
        if re.search(r"本报告(?:检索分析|整理|分析)", data_source):
            self.error(
                f"图表 {chart_id!r} 的 data_source 不能写成自指来源：{data_source!r}"
            )
        cutoff = self.search_ledger.get("data_cutoff")
        if chart_data.get("data_cutoff") != cutoff:
            self.error(
                f"图表 {chart_id!r} 的 data_cutoff 必须与检索台账一致："
                f"{chart_data.get('data_cutoff')!r} != {cutoff!r}"
            )
        source_ids = chart_data.get("source_ids")
        if (
            not isinstance(source_ids, list)
            or not source_ids
            or not all(isinstance(item, str) and item.strip() for item in source_ids)
        ):
            self.error(f"图表 {chart_id!r} 必须提供非空 source_ids 数组")
            return
        unknown = sorted(set(source_ids) - self.search_ids)
        if unknown:
            self.error(f"图表 {chart_id!r} 引用了不存在的检索记录：{unknown}")
        chart_label = " ".join(
            str(value)
            for value in (
                figure.get("title", ""),
                figure.get("data_source", ""),
            )
        )
        if re.search(r"专利|patent", chart_label, re.IGNORECASE) and not any(
            self.search_kind.get(source_id) == "patsnap_mcp" for source_id in source_ids
        ):
            self.error(f"专利图 {chart_id!r} 必须至少引用一次 Patsnap MCP 检索")
        if isinstance(chart_id, str):
            for source_id in source_ids:
                used_for = self.search_used_for.get(source_id, set())
                if chart_id not in used_for:
                    self.error(
                        f"检索记录 {source_id} 的 used_for 未登记图表 {chart_id}"
                    )
        if chart_type == "fishbone":
            categories = chart_data.get("categories")
            if not isinstance(categories, list) or len(categories) < 3:
                self.error(f"鱼骨图 {chart_id!r} 至少需要 3 个类别")
            head = chart_data.get("head")
            if not isinstance(head, dict) or not head.get("name"):
                self.error(f"鱼骨图 {chart_id!r} 缺少 head.name")

    def validate_search_strategy(self, path: Path) -> None:
        if not path.is_file() or path.stat().st_size == 0:
            self.error(f"search_strategy.xlsx 不存在或为空：{path}")
            return
        try:
            workbook = read_workbook(path)
        except Exception as error:
            self.error(f"search_strategy.xlsx 无法读取：{error}")
            return
        if list(workbook) != [STRATEGY_SHEET, PATENT_SHEET]:
            self.error(f"Excel 工作表名称不正确：{list(workbook)}")
            return
        strategy_rows = workbook[STRATEGY_SHEET]
        patent_rows = workbook[PATENT_SHEET]
        if strategy_rows and list(strategy_rows[0]) != STRATEGY_HEADERS:
            self.error(
                "search_strategy.xlsx“检索策略”表头不符合规范："
                f"{list(strategy_rows[0])}"
            )
        if patent_rows and list(patent_rows[0]) != PATENT_HEADERS:
            self.error(
                f"search_strategy.xlsx“专利清单”表头不符合规范：{list(patent_rows[0])}"
            )
        expected_searches = self.search_ledger.get("searches", [])
        expected_patents = self.search_ledger.get("patents", [])
        if not isinstance(expected_searches, list) or len(strategy_rows) != len(
            expected_searches
        ):
            self.error("search_strategy.xlsx 检索策略行数与 search_log.json 不一致")
        if not isinstance(expected_patents, list) or len(patent_rows) != len(
            expected_patents
        ):
            self.error("search_strategy.xlsx 专利清单行数与 search_log.json 不一致")

        workbook_search_ids = {
            str(row.get("检索ID", "")) for row in strategy_rows if row.get("检索ID")
        }
        if workbook_search_ids != self.search_ids:
            self.error(
                "search_strategy.xlsx 检索ID与 search_log.json 不一致："
                f"xlsx={sorted(workbook_search_ids)}，json={sorted(self.search_ids)}"
            )
        for index, row in enumerate(strategy_rows, start=2):
            for key, value in row.items():
                if re.search(
                    r"(?:示例|占位|待补|待核验|逐项核验|xxx|todo)",
                    str(value),
                    re.IGNORECASE,
                ):
                    self.error(
                        f"search_strategy.xlsx 检索策略第 {index} 行 {key} 含占位内容"
                    )
        for index, row in enumerate(patent_rows, start=2):
            number = str(row.get("公开号", "")).strip()
            if not number or re.search(
                r"(?:示例|占位|待补|待核验|逐项核验|xxx|todo)",
                number,
                re.IGNORECASE,
            ):
                self.error(f"search_strategy.xlsx 专利清单第 {index} 行缺少真实公开号")

    def load_budget(self) -> None:
        if not self.budget_file.is_file() or self.budget_file.stat().st_size == 0:
            self.error(f"章节预算文件不存在或为空：{self.budget_file}")
            return
        try:
            budget = json.loads(self.budget_file.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as error:
            self.error(f"章节预算文件无法读取：{error}")
            return
        if not isinstance(budget, dict):
            self.error("writing_budget.json 顶层必须是对象")
            return
        self.budget = budget

    def validate_budget(self, abstract: str) -> None:
        if not self.budget:
            return
        target_min = self.budget.get("target_cjk_min")
        target_max = self.budget.get("target_cjk_max")
        ratio = self.budget.get("acceptance_ratio")
        floor = self.budget.get("acceptance_floor_cjk")
        if not positive_int(target_min):
            self.error("writing_budget.json 的 target_cjk_min 必须是正整数")
            return
        if not positive_int(target_max) or target_max < target_min:
            self.error(
                "writing_budget.json 的 target_cjk_max 必须是正整数且不小于 target_cjk_min"
            )
        if ratio != 0.6:
            self.error("writing_budget.json 的 acceptance_ratio 必须为 0.6")
        expected_floor = math.ceil(target_min * 0.6)
        if floor != expected_floor:
            self.error(
                f"writing_budget.json 的 acceptance_floor_cjk 应为 "
                f"{expected_floor}，实际为 {floor!r}"
            )
        if self.min_cjk > 0 and self.min_cjk < expected_floor:
            self.error(f"--min-cjk={self.min_cjk} 低于预算下限 {expected_floor}")

        chapters = self.budget.get("chapters")
        if not isinstance(chapters, list) or not chapters:
            self.error("writing_budget.json 的 chapters 必须是非空数组")
            return
        planned_chapters: set[int] = set()
        sum_target_min = 0
        sum_floor = 0
        actual_total = 0
        for item in chapters:
            if not isinstance(item, dict):
                self.error("writing_budget.json 存在非对象章节预算")
                continue
            chapter = item.get("chapter")
            body_file = item.get("body_file")
            body_target_min = item.get("body_target_min_cjk")
            body_target_max = item.get("body_target_max_cjk")
            body_floor = item.get("body_floor_cjk")
            if not positive_int(chapter):
                self.error(f"章节预算 chapter 必须是正整数：{chapter!r}")
                continue
            if chapter in planned_chapters:
                self.error(f"writing_budget.json 第 {chapter} 章预算重复")
            planned_chapters.add(chapter)
            if not isinstance(body_file, str) or not Path(body_file).is_absolute():
                self.error(f"第 {chapter} 章 body_file 必须是绝对路径：{body_file!r}")
                continue
            body_path = resolve_reference_path(
                body_file, self.root, self.user_data_root
            ).resolve()
            if body_path != self.body_paths.get(chapter):
                self.error(
                    f"第 {chapter} 章预算 body_file 与实际正文不一致：{body_file}"
                )
            if not positive_int(body_target_min) or not positive_int(body_target_max):
                self.error(f"第 {chapter} 章正文字数目标必须是正整数")
                continue
            if body_target_max < body_target_min:
                self.error(f"第 {chapter} 章 body_target_max_cjk 小于目标下限")
            expected_body_floor = math.ceil(body_target_min * 0.6)
            if body_floor != expected_body_floor:
                self.error(
                    f"第 {chapter} 章 body_floor_cjk 应为 "
                    f"{expected_body_floor}，实际为 {body_floor!r}"
                )
                continue
            if not body_path.is_file():
                continue
            actual = cjk_count(body_path.read_text(encoding="utf-8-sig"))
            actual_total += actual
            sum_target_min += body_target_min
            sum_floor += body_floor
            if actual < body_floor:
                self.error(
                    f"第 {chapter} 章正文中文字符为 {actual}，低于预算门槛 "
                    f"{body_floor}；必须补写至少 {body_floor - actual} 字后重新校验"
                )

        if set(self.body_paths) != planned_chapters:
            self.error(
                "章节预算与实际 parts 正文不一致："
                f"预算 {sorted(planned_chapters)}，实际 {sorted(self.body_paths)}"
            )
        if sum_target_min < target_min:
            self.error(
                f"各章正文目标下限合计 {sum_target_min}，低于报告目标下限 {target_min}"
            )
        if sum_floor < expected_floor:
            self.error(
                f"各章正文门槛合计 {sum_floor}，低于报告验收下限 {expected_floor}"
            )
        if actual_total < expected_floor:
            self.error(
                f"正文中文字符合计 {actual_total}，低于验收下限 {expected_floor}；"
                "必须回到章节补充实质内容后重新校验"
            )

        summary_budget = self.budget.get("chapter_summary")
        if not isinstance(summary_budget, dict):
            self.error("writing_budget.json 缺少 chapter_summary 分配")
        else:
            summary_min = summary_budget.get("min_cjk")
            summary_max = summary_budget.get("max_cjk")
            if summary_min != 300 or summary_max != 500:
                self.error("chapter_summary 必须设置为 300—500 中文字符")
            for number, path in sorted(self.abstract_paths.items()):
                count = cjk_count(path.read_text(encoding="utf-8-sig"))
                if not (300 <= count <= 500):
                    self.error(
                        f"第 {number} 章摘要中文字符为 {count}，必须在 300—500 之间"
                    )

        abstract_budget = self.budget.get("full_abstract")
        if not isinstance(abstract_budget, dict):
            self.error("writing_budget.json 缺少 full_abstract 分配")
        else:
            abstract_min = abstract_budget.get("min_cjk")
            abstract_max = abstract_budget.get("max_cjk")
            if abstract_min != 3000 or abstract_max != 5000:
                self.error("full_abstract 必须设置为 3000—5000 中文字符")
            abstract_text = abstract_body(abstract)
            count = cjk_count(abstract_text)
            if not (3000 <= count <= 5000):
                self.error(f"全文摘要中文字符为 {count}，必须在 3000—5000 之间")

    def validate_outputs(self) -> None:
        if not self.outputs_root:
            return
        if not self.outputs_root.is_dir():
            self.error(f"交付目录不存在：{self.outputs_root}")
            return
        for filename in REQUIRED_FILES:
            path = self.outputs_root / filename
            if not path.is_file():
                self.error(f"交付目录缺少文件：{filename}")
            elif path.stat().st_size == 0:
                self.error(f"交付文件为空：{filename}")

    def validate(self) -> None:
        if not self.root.is_dir():
            self.error(f"构建目录不存在：{self.root}")
            return
        for relative_path in REQUIRED_BUILD_DIRS:
            path = self.root / relative_path
            if not path.is_dir():
                self.error(f"必需目录不存在：{path}")
        for filename in REQUIRED_MERGED_FILES:
            self.require_file(self.root / "merged" / filename, f"merged/{filename}")
        self.load_budget()
        self.validate_parts()
        self.load_search_ledger()

        report = self.require_file(self.final / "report.md", "final/report.md")
        abstract = self.require_file(self.final / "abstract.md", "final/abstract.md")
        refs = self.require_file(self.final / "refs.md", "final/refs.md")
        self.validate_report(report)
        self.validate_abstract(abstract)
        self.validate_references(report, refs)
        self.validate_search_strategy(self.final / "search_strategy.xlsx")
        self.validate_figure_data()
        self.validate_budget(abstract)
        self.validate_outputs()
        if self.outputs_root and self.outputs_root.is_dir():
            self.validate_search_strategy(self.outputs_root / "search_strategy.xlsx")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="检查专利导航报告结构、预算、检索证据、图表和正文边界"
    )
    parser.add_argument(
        "--build-root",
        type=Path,
        default=Path("/mnt/user-data/workspace/patent_navigation"),
    )
    parser.add_argument(
        "--outputs-root",
        type=Path,
        default=Path("/mnt/user-data/outputs"),
    )
    parser.add_argument(
        "--budget-file",
        type=Path,
        default=Path("/mnt/user-data/workspace/patent_navigation/writing_budget.json"),
    )
    parser.add_argument("--min-cjk", type=int, default=0)
    args = parser.parse_args()

    validator = Validator(
        args.build_root,
        args.outputs_root,
        args.budget_file,
        args.min_cjk,
    )
    print("检查项：")
    for item in CHECK_ITEMS:
        print(f"  [已检查] {item}")
    print(f"  [已检查] 预算文件 {args.budget_file}")
    print()

    validator.validate()
    for error in validator.errors:
        print(f"ERROR {error}")
    if validator.errors:
        print(f"\n校验失败：{len(validator.errors)} 个错误")
        return 1
    print("校验通过：0 个错误")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise
    except Exception as error:
        print(f"校验器执行失败：{error}", file=sys.stderr)
        raise SystemExit(1) from error

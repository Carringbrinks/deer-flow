"""Structured search-ledger helpers for patent-navigation reports.

The JSON ledger is the canonical audit record. The Excel workbook is a
deterministic two-sheet view generated from that ledger, so the report does not
depend on a model hand-building spreadsheet XML.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

STRATEGY_SHEET = "检索策略"
PATENT_SHEET = "专利清单"

STRATEGY_HEADERS = [
    "检索ID",
    "章节",
    "检索用途",
    "检索方式",
    "工具/数据库",
    "关键词/语义查询",
    "筛选参数",
    "地域范围",
    "时间范围",
    "数据截止",
    "命中数",
    "纳入分析数",
    "对应正文/图表",
    "检索时间",
    "备注",
]

PATENT_HEADERS = [
    "序号",
    "关联检索ID",
    "专利族ID",
    "公开号",
    "标题",
    "申请人",
    "申请日",
    "公开日",
    "法律状态",
    "IPC/CPC",
    "国家/地区",
    "对应正文/图表",
    "检索来源",
    "纳入原因",
]

KIND_LABELS = {
    "web_search": "Web Search",
    "patsnap_mcp": "Patsnap MCP",
    "database": "数据库",
}

PLACEHOLDER_RE = re.compile(
    r"(?:示例|占位|待补|待核验|逐项核验|your[_ -]?|xxx|\?\?\?|todo)",
    re.IGNORECASE,
)
SAMPLE_PATENT_RE = re.compile(
    r"^(?:US123456[78]B2|CN11(?:234567[89]|3456789)A|EP3456789B1|JP6789012B2|KR102345678B1)$",
    re.IGNORECASE,
)
SEARCH_ID_RE = re.compile(r"^S\d{2,}$")

_XML_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def _column_name(index: int) -> str:
    result = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        result = chr(65 + remainder) + result
    return result


def _column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference.upper())
    if letters is None:
        return 0
    value = 0
    for character in letters.group(0):
        value = value * 26 + ord(character) - 64
    return value


def _xml_value(value: object) -> str:
    text = "" if value is None else str(value)
    text = "".join(
        character
        for character in text
        if character in "\t\n\r"
        or 0x20 <= ord(character) <= 0xD7FF
        or 0xE000 <= ord(character) <= 0xFFFD
        or 0x10000 <= ord(character) <= 0x10FFFF
    )
    return escape(text)


def _cell(reference: str, value: object) -> str:
    if value is None or value == "":
        return f'<c r="{reference}"/>'
    if isinstance(value, int) and not isinstance(value, bool):
        return f'<c r="{reference}"><v>{value}</v></c>'
    text = _xml_value(value)
    return (
        f'<c r="{reference}" t="inlineStr"><is>'
        f'<t xml:space="preserve">{text}</t></is></c>'
    )


def _sheet_xml(headers: list[str], rows: list[dict[str, object]]) -> str:
    all_rows: list[list[object]] = [
        headers,
        *[[row.get(header, "") for header in headers] for row in rows],
    ]
    xml_rows = []
    for row_number, values in enumerate(all_rows, start=1):
        cells = "".join(
            _cell(f"{_column_name(column_number)}{row_number}", value)
            for column_number, value in enumerate(values, start=1)
        )
        xml_rows.append(f'<row r="{row_number}">{cells}</row>')
    last_column = _column_name(len(headers))
    last_row = len(all_rows)
    widths = "".join(
        f'<col min="{index}" max="{index}" width="{max(12, min(36, len(header) * 2 + 6))}" '
        'customWidth="1"/>'
        for index, header in enumerate(headers, start=1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<worksheet xmlns="{_XML_NS}">'
        '<sheetViews><sheetView workbookViewId="0">'
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        "</sheetView></sheetViews>"
        f"<cols>{widths}</cols>"
        f"<sheetData>{''.join(xml_rows)}</sheetData>"
        f'<autoFilter ref="A1:{last_column}{last_row}"/>'
        "</worksheet>"
    )


def validate_ledger(
    ledger: object,
    *,
    expected_chapters: set[int] | None = None,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(ledger, dict):
        return ["search_log.json 顶层必须是对象"]

    cutoff = ledger.get("data_cutoff")
    try:
        date.fromisoformat(str(cutoff))
    except (TypeError, ValueError):
        errors.append("data_cutoff 必须是 YYYY-MM-DD")
    if (
        not isinstance(ledger.get("analysis_window"), str)
        or not ledger["analysis_window"].strip()
    ):
        errors.append("analysis_window 不能为空")

    searches = ledger.get("searches")
    patents = ledger.get("patents")
    if not isinstance(searches, list) or not searches:
        errors.append("searches 必须是非空数组")
        searches = []
    if not isinstance(patents, list):
        errors.append("patents 必须是数组")
        patents = []

    search_ids: set[str] = set()
    chapters: set[int] = set()
    patsnap_ids: set[str] = set()
    for index, search in enumerate(searches, start=1):
        label = f"searches[{index}]"
        if not isinstance(search, dict):
            errors.append(f"{label} 必须是对象")
            continue
        search_id = search.get("id")
        if not isinstance(search_id, str) or not SEARCH_ID_RE.fullmatch(search_id):
            errors.append(f"{label}.id 必须是 S01 形式")
        elif search_id in search_ids:
            errors.append(f"{label}.id 重复：{search_id}")
        else:
            search_ids.add(search_id)

        chapter = search.get("chapter")
        if not isinstance(chapter, int) or isinstance(chapter, bool) or chapter < 1:
            errors.append(f"{label}.chapter 必须是正整数")
        else:
            chapters.add(chapter)

        kind = search.get("kind")
        if kind not in KIND_LABELS:
            errors.append(f"{label}.kind 必须是 {sorted(KIND_LABELS)}")
        tool = search.get("tool")
        if not isinstance(tool, str) or not tool.strip():
            errors.append(f"{label}.tool 不能为空")
        elif kind == "patsnap_mcp" and not tool.startswith("patsnap-search_"):
            errors.append(f"{label}.tool 必须使用 patsnap-search_ MCP 工具")
        if kind == "patsnap_mcp" and isinstance(search_id, str):
            patsnap_ids.add(search_id)

        for key in ("purpose", "query", "region", "time_range"):
            value = search.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}.{key} 不能为空")
            elif PLACEHOLDER_RE.search(value):
                errors.append(f"{label}.{key} 含占位或示例内容")

        filters = search.get("filters")
        if filters is None or filters == "" or filters == {} or filters == []:
            errors.append(f"{label}.filters 不能为空；无筛选时写“未设置”")
        if PLACEHOLDER_RE.search(json.dumps(filters, ensure_ascii=False)):
            errors.append(f"{label}.filters 含占位内容")

        hit_count = search.get("hit_count")
        if hit_count is None or hit_count == "":
            errors.append(f"{label}.hit_count 必须填写；无法取得时写“未披露”")
        returned_count = search.get("returned_count")
        if (
            not isinstance(returned_count, int)
            or isinstance(returned_count, bool)
            or returned_count < 0
        ):
            errors.append(f"{label}.returned_count 必须是非负整数")

        used_for = search.get("used_for")
        if (
            not isinstance(used_for, list)
            or not used_for
            or not all(isinstance(item, str) and item.strip() for item in used_for)
        ):
            errors.append(f"{label}.used_for 必须是非空字符串数组")

        retrieved_at = search.get("retrieved_at")
        try:
            datetime.fromisoformat(str(retrieved_at).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            errors.append(f"{label}.retrieved_at 必须是 ISO 8601 时间")

    patent_ids: set[str] = set()
    patent_counts: dict[str, int] = {}
    for index, patent in enumerate(patents, start=1):
        label = f"patents[{index}]"
        if not isinstance(patent, dict):
            errors.append(f"{label} 必须是对象")
            continue
        patent_id = patent.get("id")
        if not isinstance(patent_id, str) or not patent_id.strip():
            errors.append(f"{label}.id 不能为空")
        elif patent_id in patent_ids:
            errors.append(f"{label}.id 重复：{patent_id}")
        else:
            patent_ids.add(patent_id)
        search_id = patent.get("search_id")
        if search_id not in search_ids:
            errors.append(f"{label}.search_id 未指向有效检索：{search_id!r}")
        else:
            patent_counts[str(search_id)] = patent_counts.get(str(search_id), 0) + 1
        number = patent.get("patent_number")
        if not isinstance(number, str) or not number.strip():
            errors.append(f"{label}.patent_number 不能为空")
        elif SAMPLE_PATENT_RE.match(number.strip()) or PLACEHOLDER_RE.search(number):
            errors.append(f"{label}.patent_number 是示例或占位专利号：{number!r}")
        for key in ("title", "assignee", "inclusion_reason"):
            value = patent.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}.{key} 不能为空")
            elif PLACEHOLDER_RE.search(value):
                errors.append(f"{label}.{key} 含占位内容")
        for key in (
            "family_id",
            "application_date",
            "publication_date",
            "legal_status",
            "ipc",
            "jurisdiction",
        ):
            value = patent.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}.{key} 不能为空；未知时写“—”")
            elif key in {"application_date", "publication_date"} and value != "—":
                try:
                    date.fromisoformat(value)
                except ValueError:
                    errors.append(f"{label}.{key} 必须为 YYYY-MM-DD 或“—”")
        used_for = patent.get("used_for")
        if (
            not isinstance(used_for, list)
            or not used_for
            or not all(isinstance(item, str) and item.strip() for item in used_for)
        ):
            errors.append(f"{label}.used_for 必须是非空字符串数组")

    if not patents:
        errors.append("patents 必须至少包含一条实际纳入分析的专利")
    if not patsnap_ids:
        errors.append("必须至少记录一次 Patsnap MCP 专利检索")
    for search in searches:
        if not isinstance(search, dict) or search.get("kind") != "patsnap_mcp":
            continue
        search_id = search.get("id")
        expected = search.get("returned_count")
        actual = patent_counts.get(str(search_id), 0)
        if (
            isinstance(expected, int)
            and not isinstance(expected, bool)
            and expected != actual
        ):
            errors.append(
                f"{search_id} 的 returned_count={expected}，"
                f"专利清单实际登记 {actual} 条；每条纳入分析的专利都必须逐件记录"
            )

    if expected_chapters is not None:
        missing = sorted(expected_chapters - chapters)
        if missing:
            errors.append(f"以下章节没有检索记录：{missing}")
    return errors


def load_ledger(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except OSError as error:
        raise ValueError(f"无法读取检索台账 {path}：{error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"检索台账不是有效 JSON：{error}") from error
    if not isinstance(value, dict):
        raise ValueError("检索台账顶层必须是对象")
    return value


def _strategy_rows(ledger: dict) -> list[dict[str, object]]:
    cutoff = ledger.get("data_cutoff", "")
    rows = []
    for search in ledger.get("searches", []):
        if not isinstance(search, dict):
            continue
        rows.append(
            {
                "检索ID": search.get("id", ""),
                "章节": f"第{search.get('chapter', '')}章",
                "检索用途": search.get("purpose", ""),
                "检索方式": KIND_LABELS.get(search.get("kind"), search.get("kind", "")),
                "工具/数据库": search.get("tool", ""),
                "关键词/语义查询": search.get("query", ""),
                "筛选参数": json.dumps(
                    search.get("filters", ""), ensure_ascii=False, separators=(",", ":")
                ),
                "地域范围": search.get("region", ""),
                "时间范围": search.get("time_range", ""),
                "数据截止": cutoff,
                "命中数": search.get("hit_count", ""),
                "纳入分析数": search.get("returned_count", ""),
                "对应正文/图表": ", ".join(search.get("used_for", [])),
                "检索时间": search.get("retrieved_at", ""),
                "备注": search.get("notes", ""),
            }
        )
    return rows


def _patent_rows(ledger: dict) -> list[dict[str, object]]:
    search_by_id = {
        search.get("id"): search
        for search in ledger.get("searches", [])
        if isinstance(search, dict)
    }
    rows = []
    for index, patent in enumerate(ledger.get("patents", []), start=1):
        if not isinstance(patent, dict):
            continue
        search = search_by_id.get(patent.get("search_id"), {})
        rows.append(
            {
                "序号": index,
                "关联检索ID": patent.get("search_id", ""),
                "专利族ID": patent.get("family_id", ""),
                "公开号": patent.get("patent_number", ""),
                "标题": patent.get("title", ""),
                "申请人": patent.get("assignee", ""),
                "申请日": patent.get("application_date", ""),
                "公开日": patent.get("publication_date", ""),
                "法律状态": patent.get("legal_status", ""),
                "IPC/CPC": patent.get("ipc", ""),
                "国家/地区": patent.get("jurisdiction", ""),
                "对应正文/图表": ", ".join(patent.get("used_for", [])),
                "检索来源": search.get("tool", ""),
                "纳入原因": patent.get("inclusion_reason", ""),
            }
        )
    return rows


def write_workbook(ledger: dict, output: Path) -> None:
    strategy_xml = _sheet_xml(STRATEGY_HEADERS, _strategy_rows(ledger))
    patent_xml = _sheet_xml(PATENT_HEADERS, _patent_rows(ledger))
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        "</Types>"
    )
    package_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{_PKG_REL_NS}">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<workbook xmlns="{_XML_NS}" xmlns:r="{_REL_NS}">'
        "<sheets>"
        f'<sheet name="{STRATEGY_SHEET}" sheetId="1" r:id="rId1"/>'
        f'<sheet name="{PATENT_SHEET}" sheetId="2" r:id="rId2"/>'
        "</sheets></workbook>"
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{_PKG_REL_NS}">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
        "</Relationships>"
    )
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<styleSheet xmlns="{_XML_NS}">'
        '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
        '<borders count="1"><border/></borders>'
        '<cellStyleXfs count="1"><xf/></cellStyleXfs>'
        '<cellXfs count="1"><xf xfId="0"/></cellXfs>'
        "</styleSheet>"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", package_rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        archive.writestr("xl/styles.xml", styles)
        archive.writestr("xl/worksheets/sheet1.xml", strategy_xml)
        archive.writestr("xl/worksheets/sheet2.xml", patent_xml)


def _cell_text(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.get("t")
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(f"{{{_XML_NS}}}t"))
    value = cell.find(f"{{{_XML_NS}}}v")
    raw = "" if value is None else value.text or ""
    if cell_type == "s" and raw:
        try:
            return shared_strings[int(raw)]
        except (ValueError, IndexError):
            return ""
    return raw


def read_workbook(path: Path) -> dict[str, list[dict[str, str]]]:
    with ZipFile(path) as archive:
        names = archive.namelist()
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall(f"{{{_XML_NS}}}si"):
                shared.append(
                    "".join(node.text or "" for node in item.iter(f"{{{_XML_NS}}}t"))
                )

        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        relmap = {item.get("Id"): item.get("Target", "") for item in rels}
        result: dict[str, list[dict[str, str]]] = {}
        for sheet in workbook.findall(f".//{{{_XML_NS}}}sheet"):
            name = sheet.get("name", "")
            relationship_id = sheet.get(f"{{{_REL_NS}}}id")
            target = relmap.get(relationship_id, "")
            target = target.lstrip("/")
            if not target.startswith("xl/"):
                target = f"xl/{target}"
            root = ET.fromstring(archive.read(target))
            rows = root.findall(f".//{{{_XML_NS}}}sheetData/{{{_XML_NS}}}row")
            values_by_row: list[dict[int, str]] = []
            for row in rows:
                values: dict[int, str] = {}
                for cell in row.findall(f"{{{_XML_NS}}}c"):
                    reference = cell.get("r", "")
                    column = _column_index(reference)
                    if column:
                        values[column] = _cell_text(cell, shared)
                values_by_row.append(values)
            if not values_by_row:
                result[name] = []
                continue
            headers = [
                values_by_row[0].get(index, "")
                for index in range(1, max(values_by_row[0]) + 1)
            ]
            records = []
            for values in values_by_row[1:]:
                record = {
                    header: values.get(index, "")
                    for index, header in enumerate(headers, start=1)
                    if header
                }
                if any(record.values()):
                    records.append(record)
            result[name] = records
        return result

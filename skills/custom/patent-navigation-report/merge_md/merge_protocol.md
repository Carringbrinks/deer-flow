# 专利导航报告合并协议

本协议定义专利导航报告的强制合并流程。执行第3步“整合输出”时，必须先读取本文件，并按本文件完成所有中间产物与最终文件。

## 路径约定

- **构建目录**：`/mnt/user-data/workspace/patent_navigation/`（所有过程文件）
- **交付目录**：`/mnt/user-data/outputs/`（仅最终文件，供 `present_files` 呈现）

严禁把 `/mnt/user-data/workspace/patent_navigation/parts/`、`/mnt/user-data/workspace/patent_navigation/merged/`、`/mnt/user-data/workspace/patent_navigation/assets/` 等过程内容写入 `/mnt/user-data/outputs/`。

## 核心原则

先分类合并（摘要 / 正文 / 参考文献）→ 生成中间汇总文件 → 再统一合并为最终报告。严禁跨步、跳过 `/mnt/user-data/workspace/patent_navigation/merged/` 或直接拼接最终报告。

## 输入与输出结构

```
/mnt/user-data/workspace/patent_navigation/      ← 构建目录（过程文件）
├── writing_budget.json         ← 章节与摘要60%门槛预算
├── search_log.json             ← 结构化检索与专利台账（源文件）
├── parts/                      ← 逐章生成产物
│   ├── part_01_chapter01.md
│   ├── part_01_chapter01_refs.md
│   ├── part_01_chapter01_abstract.md
│   ├── part_02_chapter02.md
│   ├── part_02_chapter02_refs.md
│   ├── part_02_chapter02_abstract.md
│   ├── ...
│   └── part_NN_chapterNN_abstract.md
│
├── assets/
│   ├── charts/                 ← 图表图片文件（PNG / SVG）
│   │   ├── fig_1_1_xxx.png
│   │   ├── fig_1_2_xxx.png
│   │   └── ...
│   └── data/                   ← 绘图 JSON 与数据登记清单
│       ├── data_1_1_xxx.json
│       ├── data_1_2_xxx.json
│       └── report_manifest.json
│
├── merged/                     ← 中间合并结果（强制生成）
│   ├── abstracts.md            ← 各章摘要整合后的全文摘要（初版）
│   ├── body.md                 ← 所有章节正文合并结果
│   └── references.md           ← 去重+重编号后的参考文献全集
│
└── final/                      ← 最终文件暂存区
    ├── report.md               ← 最终整合报告（标题 + 摘要 + 正文 + 参考文献）
    ├── abstract.md             ← 最终润色后的全文摘要
    ├── refs.md                 ← 最终参考文献
    └── search_strategy.xlsx    ← 由 search_log.json 生成，只保留两个工作表

/mnt/user-data/outputs/         ← 交付目录（最后复制）
├── report.md
├── abstract.md
├── refs.md
└── search_strategy.xlsx
```

## 标准化合并流程

### 步骤 A：合并章节摘要 → abstracts.md

输入来源：
- `/mnt/user-data/workspace/patent_navigation/parts/*_abstract.md`

全文摘要只能来自逐章摘要：
- 合法来源仅为 `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX_abstract.md`。
- 不允许使用 `/mnt/user-data/workspace/patent_navigation/parts/part_00_abstract.md` 或其他全局摘要草稿作为输入。
- 各章摘要整合结果保存为 `/mnt/user-data/workspace/patent_navigation/merged/abstracts.md`，再同步为 `/mnt/user-data/workspace/patent_navigation/final/abstract.md`。

处理规则：
1. 按章节编号顺序读取（chapter01 → chapterNN）。
2. ⚠️ **去除章节标题**：扫描每章摘要，删除所有形式的章节标题、编号和标签，包括但不限于：`### 本章摘要`、`# 第一章`、`第X章`、`一、`、`1.1` 等。
3. 提取关键信息并压缩整合，禁止简单拼接。
4. 统一语言风格，形成连贯的全文摘要。
5. 合并后的摘要不得保留小标题或章节划分，必须是一个整体段落或几个连续段落，禁止分章展示。
6. 不得包含图片语法或 `[citation:...]` 标记。
7. **报告标题与摘要结构**：确定最终报告标题，然后紧接 `# 摘要`，中间不得插入目录、写作要求或生成说明。

输出格式：

```markdown
# {报告标题}

# 摘要

<整合后的全文摘要（3000-5000字）>
```

保存路径：
- `/mnt/user-data/workspace/patent_navigation/merged/abstracts.md`

### 步骤 B：合并所有章节正文 → body.md

输入来源：
- `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX.md`

处理规则：
1. 按章节编号顺序读取。
2. 原样拼接正文内容。
3. 保留原始 Markdown 标题结构。
4. 不插入摘要或参考文献。
5. 保留正文中的图表 Markdown 语法，不得保留内联引用或参考链接。
6. ⚠️ **标题层级校验与自动修复**：合并前逐章扫描，确保每章正文以 `# `（一级标题）开头。若章节正文存在以下问题，必须执行自动修复：
   - **章节标题从二级开始**：若正文第一个标题为 `## 第X章` 或类似二级标题，将其提升为 `# `（一级标题），同时将本章内所有 `### ` 降级为 `## `、`#### ` 降级为 `### `，依此类推（全体降一级）。
   - **章节标题缺失**：若正文开头无 `# ` 标题，根据章节编号自动补充 `# 第X章 <章节名称>`（章节名称从 `/data2/deer-flow/skills/custom/patent-navigation-report/template/report_template.md` 或 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain_name}/report_outline.md` 获取）。
   - **标题跳级**：若出现从 `# ` 直接跳到 `### `（跳过 `## `）的情况，在中间插入 `## ` 或将 `### ` 降为 `## `。
7. ⚠️ **图表绝对路径校验**：所有图片必须写成 `![](/mnt/user-data/workspace/patent_navigation/assets/charts/...)`，alt 为空；图片下方只保留一条 `*图X-X 标题. 数据来源：来源*` 题注。发现相对路径、裸文件名、远程图片、非空 alt 或重复图题时必须修正。
8. ⚠️ **内容净化**：删除“本章将介绍”“以下为”“输出：”“撰写要求”“保存到某路径”“生成完成后”等编辑提示、生成步骤、内部路径、校验日志和交付说明；同时删除“按照《专利导航指南》的强制要求”“依据国标”“本章采用某分析框架”“从某框架的国标依据看”“形成某逻辑链条”等方法说明。
9. ⚠️ **章节间空行**：在各章正文之间插入一个空行，确保每个 `# 第X章` 前均有空行；没有空行时 Pandoc 不会将该行识别为一级标题。

保存路径：
- `/mnt/user-data/workspace/patent_navigation/merged/body.md`

### 步骤 C：合并参考文献 → references.md

输入来源：
- `/mnt/user-data/workspace/patent_navigation/parts/*_refs.md`

处理规则：
1. 读取所有 `.md` 文件中的内容，仅提取 `1. [名称](URL或绝对文件路径)` 格式的编号列表条目；忽略所有非列表内容（标题行、分隔线、空行、说明文字等）。
2. ⚠️ **强制去除标题与分组**：删除所有章节标题（如 `## 第一章 参考文献`）、分组标签（如 `### 中文文献`、`### 英文文献`）和任何非列表文本。只保留纯净的编号列表条目。
3. 执行去重：按引用目标（URL或绝对文件路径）去重。
4. 保留首次出现项。
5. 全局重新编号（1 → N）。
6. 输出格式：纯净的 `1. [名称](URL或绝对文件路径)` 列表，不含任何标题、分组或说明。
7. 最终参考文献是各章实际使用来源的独立并集。正文不建立引用编号，因此不要求正文逐项回链。

输出格式：

```markdown
# 参考文献

1. [文献A](URL或绝对文件路径)
2. [文献B](URL或绝对文件路径)
```

参考文献标题必须严格为 `# 参考文献`，不得写成“参考文献与数据来源”或其他复合标题。标题后直接进入编号文献，不得出现分组标题、说明、统计口径或局限性备注；编号统一使用 `1.`、`2.`，不得使用 `[1]`。

保存路径：
- `/mnt/user-data/workspace/patent_navigation/merged/references.md`

### 步骤 D：生成最终 Markdown 文件

必须按以下顺序生成：

1. 将 `/mnt/user-data/workspace/patent_navigation/merged/abstracts.md` 复制或同步为 `/mnt/user-data/workspace/patent_navigation/final/abstract.md`，可在不改变事实依据的前提下进行最终润色。
2. 将 `/mnt/user-data/workspace/patent_navigation/merged/references.md` 复制或同步为 `/mnt/user-data/workspace/patent_navigation/final/refs.md`。
3. 由 `/mnt/user-data/workspace/patent_navigation/search_log.json` 生成 `/mnt/user-data/workspace/patent_navigation/final/search_strategy.xlsx`；该工作簿必须且只能包含“检索策略”和“专利清单”两个工作表。
4. 按以下顺序拼接生成 `/mnt/user-data/workspace/patent_navigation/final/report.md`：
   - `/mnt/user-data/workspace/patent_navigation/final/abstract.md`
   - `/mnt/user-data/workspace/patent_navigation/merged/body.md`
   - `/mnt/user-data/workspace/patent_navigation/final/refs.md`

可使用以下命令（在沙箱内执行）：

```bash
{
  cat /mnt/user-data/workspace/patent_navigation/final/abstract.md
  printf '\n\n'
  cat /mnt/user-data/workspace/patent_navigation/merged/body.md
  printf '\n\n'
  cat /mnt/user-data/workspace/patent_navigation/final/refs.md
} > /mnt/user-data/workspace/patent_navigation/final/report.md
```

`report.md` 必须仅由报告标题、摘要、正文、参考文献组成，不得混入章节草稿、临时说明、评估记录、脚本说明或生成步骤。检索记录不并入 `report.md`。

Markdown 报告结构中，报告标题和 `# 摘要` 必须是前两个非空行。Markdown 不手写目录或目录链接。报告标题和摘要不加数字序号；章标题只保留“第一章”等章节序号，不叠加自动编号前缀。最终交付不生成 DOCX。

报告标题后不得出现副标题、封面元数据表、报告日期、导航参数或关键词；`# 摘要` 必须紧跟报告标题。`report.md` 必须实际包含摘要正文，不得只保留独立 `abstract.md` 而从第一章开始。

### 步骤 E：生成检索 Excel

执行：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/build_search_strategy_xlsx.py \
  --input /mnt/user-data/workspace/patent_navigation/search_log.json \
  --output /mnt/user-data/workspace/patent_navigation/final/search_strategy.xlsx
```

工作簿必须且只能包含“检索策略”和“专利清单”两个工作表。每章至少一次检索，所有实际纳入分析的专利逐件登记，专利图表通过 `source_ids` 回溯到检索记录。

不得生成 DOCX，也不得调用模型或脚本执行 Markdown 到 Word 转换。

### 步骤 F：复制到交付目录并验收

```bash
mkdir -p /mnt/user-data/outputs
cp \
  /mnt/user-data/workspace/patent_navigation/final/report.md \
  /mnt/user-data/workspace/patent_navigation/final/abstract.md \
  /mnt/user-data/workspace/patent_navigation/final/refs.md \
  /mnt/user-data/workspace/patent_navigation/final/search_strategy.xlsx \
  /mnt/user-data/outputs/

python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/validate_report_package.py \
  --build-root /mnt/user-data/workspace/patent_navigation \
  --outputs-root /mnt/user-data/outputs \
  --budget-file /mnt/user-data/workspace/patent_navigation/writing_budget.json
```

验收器按 `/mnt/user-data/workspace/patent_navigation/writing_budget.json` 检查各章门槛和正文总字数。复制完成后必须呈现四个最终交付文件。

## 强约束规则

- 合并前必须存在 `/mnt/user-data/workspace/patent_navigation/writing_budget.json`，且每章正文达到该章60%门槛；任一章节不足时必须补写，不得合并。
- 必须先生成 `/mnt/user-data/workspace/patent_navigation/merged/abstracts.md`、`/mnt/user-data/workspace/patent_navigation/merged/body.md`、`/mnt/user-data/workspace/patent_navigation/merged/references.md`。
- 摘要必须整合生成，禁止简单拼接。
- 摘要必须是报告正文的一部分；不能只存在于独立 `abstract.md`。
- 正文必须按章节顺序完整拼接。
- 参考文献必须去重并统一编号。
- 正文和摘要不得出现 `[citation:...]`、参考链接或脚注链接；参考文献作为独立来源清单保留，并与各章参考文献并集一致。
- `/mnt/user-data/workspace/patent_navigation/final/report.md` 必须由 `/mnt/user-data/workspace/patent_navigation/final/abstract.md`、`/mnt/user-data/workspace/patent_navigation/merged/body.md`、`/mnt/user-data/workspace/patent_navigation/final/refs.md` 拼接得到。
- 五类布局图是最高优先级候选，不是固定必选数量；正文完成后根据分析需要和数据可得性决定是否生成。没有数据时不生成。
- 绘图数据只保存到 `/mnt/user-data/workspace/patent_navigation/assets/data/`，并由 `/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json` 作为编号、标题、图片绝对路径、JSON 绝对路径和数据来源的唯一配置源。
- 正文图片必须使用 `/mnt/user-data/workspace/patent_navigation/assets/charts/` 下的绝对路径，alt 为空，图片下方只有一条含数据来源的题注。
- `search_log.json` 必须覆盖全部章节；智慧芽 MCP 或其他专利检索必须记录；`search_strategy.xlsx` 由该台账生成并通过内容一致性检查。
- 最终交付不得包含 `report.docx`、`report_local.md` 或其他转换中间文件。
- 交付目录只能包含 `report.md`、`abstract.md`、`refs.md` 和 `search_strategy.xlsx`。
- 参考文献只能是一级标题 `# 参考文献` 加连续编号条目，不得有分组标题、说明或混合数据来源章节。
- 数据来源、检索策略、研究方法、分析流程、质量控制和报告结构不得作为独立章节。
- 正文不得出现标准合规说明或方法论自述；需要说明章节结构时直接写分析对象和顺序。
- 合并完成后必须运行 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/validate_report_package.py`，检查预算、绝对路径、正文边界、检索台账、图表来源和 Excel 双表。

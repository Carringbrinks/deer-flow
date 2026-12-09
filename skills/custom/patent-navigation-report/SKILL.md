---
name: patent-navigation-report
description: 撰写专业级专利导航报告（Patent Navigation Report），面向特定行业与区域，按领域模块组织专利、产业、区域和主体分析。当用户请求撰写、生成、起草专利导航报告、专利景观分析、专利战略报告或政府/企业专利情报报告时触发。也适用于专利分析、技术专利布局、行业专利竞争情报、专利战略决策等场景。触发词：“专利导航”、“patent navigation”、“专利景观”、“patent landscape”，或任何要求分析专利数据以支持战略决策的请求。
---

# 专利导航报告 — 模块化框架

本技能提供从项目启动、逐章检索、写作、图表生成到交付验收的模块化流程。分析方法在内部按 GB/T 39551 系列标准组织；最终正文只写分析内容和结论，不解释方法所依据的标准，也不出现“按标准”“本章采用某框架”等提示词痕迹。领域知识从 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/` 下的子模块动态加载。

**路径硬约束**：本技能涉及的所有文件创建、读取、写入、图片链接、JSON 登记和合并操作必须使用绝对路径。正文图片必须使用 `/mnt/user-data/workspace/patent_navigation/assets/charts/` 下的绝对路径；相对路径、裸文件名、`http(s)` 图片链接和过程目录图片链接均由验收器阻断。

报告以专利数据为核心，融合产业、科技、经济等数据，服务区域或主体的竞争定位与技术方向判断。标准、方法论和检索控制只约束内部工作，不进入面向读者的正文。

## 架构

```
/data2/deer-flow/skills/custom/patent-navigation-report/
├── SKILL.md                          ← 你在这里（主框架）
├── template/
│   └── report_template.md            ← 通用报告模板
├── methodology/
│   └── general_methodology.md        ← 通用数据采集与分析方法论
├── writing_style/
│   └── guidelines.md                 ← 语体、规范和论证模式
├── plotting/
│   └── chart_specification.md        ← 图表类型、格式和配色方案
├── references/
│   ├── search_strategy_template.md   ← 检索记录模板
│   └── writing_budget_template.json  ← 60%验收门槛与章节预算模板
├── merge_md/
│   └── merge_protocol.md             ← 合并协议与最终交付文件生成规范
├── scripts/
│   ├── check_writing_budget.py       ← 章节级篇幅门禁
│   ├── search_strategy_io.py         ← 检索 JSON 与 Excel 双表读写
│   ├── build_search_strategy_xlsx.py ← 从 search_log.json 生成检索 Excel
│   ├── markdown_tables.py            ← 验收时的 Markdown 表格解析
│   ├── render_fishbone.py            ← 从结构化 JSON 绘制标准鱼骨图
│   ├── render_chart_reference.py     ← 从单一manifest生成唯一图表引用块
│   └── validate_report_package.py    ← 内容、资源和交付验收
└── domain_knowledge/
    ├── carbon-fiber/                 ← 碳纤维领域子模块
    │   ├── domain_knowledge.md       ← 行业术语、IPC、企业、区域
    │   ├── methodology.md            ← 领域专属分析框架
    │   └── report_outline.md         ← 领域专属章节大纲
    └── industrial-textiles/          ← 产业用纺织品领域子模块
        ├── domain_knowledge.md
        ├── methodology.md
        └── report_outline.md
```

## 渐进式加载协议

1.  **阅读本 SKILL.md** — 掌握工作流、专利导航模型与写作边界。
2.  **加载领域模块** — 阅读 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain}/domain_knowledge.md` 获取行业背景、关键技术与核心竞合主体。
3.  **加载领域方法论** — 阅读 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain}/methodology.md` 获取领域专属的产业链分解与分析框架。
4.  **加载领域大纲** — 阅读 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain}/report_outline.md` 获取定制化的章节与重点内容布局，内容为空时按照通用模板布局。
5.  **开始逐章写作前加载检索记录模板** — 阅读 `/data2/deer-flow/skills/custom/patent-navigation-report/references/search_strategy_template.md`。每章先检索并登记，再写正文；检索记录、专利清单和图表来源是验收条件。
6.  **按需加载**：
    *   `/data2/deer-flow/skills/custom/patent-navigation-report/template/report_template.md` — 通用模板，在没有特定领域大纲或者领域大纲文件为空时作为后备框架。
    *   `/data2/deer-flow/skills/custom/patent-navigation-report/methodology/general_methodology.md` — 通用方法论，用于补充领域专属方法论中未尽的通用分析范式。
    *   `/data2/deer-flow/skills/custom/patent-navigation-report/writing_style/guidelines.md` — 遵循决策支持导向的写作规范与表达要求。
    *   `/data2/deer-flow/skills/custom/patent-navigation-report/plotting/chart_specification.md` — 标准化图表绘制、单一配置源、JSON 数据与配色方案。
    *   `/data2/deer-flow/skills/custom/patent-navigation-report/merge_md/merge_protocol.md` — 报告最终整合、Excel 生成和交付验收协议（执行第3步时必须加载）。

## 可用领域模块

当前可用领域：

| 领域 | 路径 | 覆盖范围 |
|------|------|----------|
| 碳纤维 | `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/carbon-fiber/` | PAN基碳纤维、复合材料、纺织融合 |
| 产业用纺织品（高端面料） | `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/industrial-textiles/` | 战略新材料、医疗卫生、生态环保三大子领域 |

添加新领域：在 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/` 下创建子文件夹，包含三个必需文件（`domain_knowledge.md`、`methodology.md`、`report_outline.md`）。

## 核心原则

专利导航报告本质上是**以专利数据为核心的决策支持文件**，绝非单纯的专利信息罗列或学术论文。其核心价值在于全景式分析区域发展定位、产业竞争格局或企业经营决策方向，以服务创新资源有效配置和提高决策精准度。每个分析发现都必须满足：

*   **数据锚定**：与具体的定量证据（专利族数量、增长率、集中度等）紧密挂钩。
*   **因果解释**：不仅展示数据趋势，更要深入解释其背后的技术、市场或政策动因。
*   **战略可执行**：分析结论必须与具体、可落地的“导航”建议相连接（如产业布局结构优化路径、企业整合引进培育路径等）。
*   **多层级透视**：按**全球 → 国家 → 区域 → 地方**组织分析，但正文直接呈现实质性比较，不解释层级要求的出处。
*   **多维数据融合**：以专利数据为核心，深度融合产业、科技、经济、法律、政策等信息资源。
*   **过程规范**：按“信息采集 → 数据处理 → 专利导航分析”执行。
*   **检索强制留痕**：每章先检索；所有 Web Search、智慧芽 MCP 或其他数据库查询，以及实际纳入分析的专利，都必须写入 `/mnt/user-data/workspace/patent_navigation/search_log.json`，再生成 `/mnt/user-data/outputs/search_strategy.xlsx`。工作簿固定包含“检索策略”“专利清单”两个工作表。
*   **五类图最高优先级但非必需**：产业链鱼骨图、产业区域分布图、重大项目分布图、重点企业（人才）分布图和产品品牌分布图是布局图的优先候选。当正文分析需要且存在可追溯数据时，按最高优先级生成；没有数据支撑时不生成，不得虚构。
*   **图表单一配置源**：每张图的编号、标题、图片绝对路径、JSON 绝对路径、数据来源统一登记在 `/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json`。正文只允许一个空 alt 图片引用加一条带数据来源的题注，不得在图片 alt 中重复标题。
*   **绘图数据可复现**：绘图数据统一保存为 JSON，并通过 `report_manifest.json` 登记图片与 JSON 的对应关系；不要求另存 CSV。
*   **正文无引用链接**：所有专利导航报告的正文、摘要和图下解释都不出现 `[citation:...]`、参考链接或脚注链接。来源继续登记在检索台账、图表 JSON 和章末参考文献中；最终 `/mnt/user-data/outputs/refs.md` 作为独立来源清单保留。
*   **绝对路径**：所有文件操作和资源链接必须使用绝对路径；正文图片必须指向 `/mnt/user-data/workspace/patent_navigation/assets/charts/`，不得使用相对路径。
*   **逻辑严密**：分析应形成“证据 → 判断 → 导航含义”的闭环；不在正文解释所使用模型的名称或理论出处。
*   **成果可用**：提供结论清晰、建议可操作的分析报告与数据集。
*   **报告内容纯净**：最终报告只呈现报告标题、摘要、正文和参考文献。生成步骤、文件路径、提示词、校验日志、交付说明、标准合规说明和方法论自述不得进入正式报告。

报告遵循**四段式架构**：

1. **背景与战略定位** — 产业概述、战略重要性
2. **政策比较分析** — 跨国/跨区域政策比较
3. **专利数据分析** — 多维度定量专利分析
4. **战略建议** — 问题-解决结构的政策指导

---

## 工作流

### 第0步：确认需求

**用户应在一开始将需求确认内容全部写入一份 Markdown 文档中并上传/提供。** 该需求文档应尽可能覆盖以下信息：

1.  **目标领域**：导航涉及的技术或行业边界。
2.  **导航类型**（与国标5类对应）：
    *   **区域规划类专利导航**：支撑区域规划决策。
    *   **产业规划类专利导航**：支撑产业创新发展规划决策。
    *   **企业经营类专利导航**：支撑企业投资并购、上市、技术创新、产品开发等经营活动决策。
    *   **研发活动类专利导航**：支撑研发立项评价、辅助研发过程决策。
    *   **人才管理类专利导航**：支撑人才遴选、人才评价等人才管理决策。
3.  **地理范围**：需要覆盖的行政或经济区域层级。
4.  **细分领域**：需要深入剖析的具体技术分支。
5.  **对标对象**：需重点分析的创新主体或人才团队。
6.  **报告用途**：指导政策制定、嵌入企业管理、支撑研发或人才方案等。
7.  **时间范围（分析窗口）**：数据检索的历史时段（如 `{TIME_RANGE_START}`–`{TIME_RANGE_END}` 或“近十年”）。这是分析覆盖的年份跨度，**不是**数据截止日期。
8.  **报告篇幅**：综合型（~25万字）还是聚焦型（~15-20万字）。
9.  **数据截止日期**（系统或需求文档给出）：统计/检索数据新鲜度时点。优先采用需求文档明确指定的「数据截止日期」；未指定时使用上下文 `<current_date>`（生成当日）。与第 7 条「时间范围」严格区分，不得用分析窗口终点、固定年中日或规范中的静态年份示例冒充截止日。
10. **其他特殊要求**（可选）：用户对报告格式、侧重点、输出方式等的额外说明。
11. **五类优先布局图**：产业链鱼骨图、产业区域分布图、重大项目分布图、重点企业（人才）分布图和产品品牌分布图是优先候选，不是默认必选数量。正文需要且数据可得时优先考虑；没有数据时不生成。

**⚠️ 重要判断逻辑：**
- **如果用户已上传或提供了需求文档（.md）**：直接解析文档内容，提取上述各项需求信息，进入第1步。无需再次向用户逐项确认。
- **如果用户未提供需求文档**：主动向用户确认上述信息，待用户明确回复后再进入第1步。不得在需求未明确的情况下直接开始撰写。

**篇幅预算硬约束**：开始正文写作前必须创建 `/mnt/user-data/workspace/patent_navigation/writing_budget.json`。用户要求“15—20万字”时，目标下限取 150,000 中文字符、上限取 200,000，验收下限为目标下限的 60%，即 90,000 中文字符；综合型目标下限为 250,000 时，验收下限为 150,000。各章目标下限合计不得低于报告目标下限，各章门槛按该章目标下限的 60% 计算。章节和摘要预算使用 `/data2/deer-flow/skills/custom/patent-navigation-report/references/writing_budget_template.json` 的结构。

**领域模块选择：**
根据第0步确认的目标领域，加载对应的领域知识文件，为精准的信息采集和分析提供支撑。

### 第1步：加载领域模块

根据目标领域，加载对应的领域知识模块：
```text
/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain_name}/domain_knowledge.md
/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain_name}/methodology.md
/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain_name}/report_outline.md
```

### 第1.5步：前期调研、章节框架与候选图表规划

先进行有限的前期调研，目的是确定章节框架、核心问题、证据需求和候选图表，不在这一阶段完成全文所有检索，也不生成实际图表。

#### 1.5.0 前期调研与章节框架

1. 读取需求文档，明确目标领域、导航类型、地理范围、分析窗口、数据截止日期、报告用途和篇幅。
2. 使用领域知识、政策概况、行业资料、代表性专利和已有数据，判断各章节是否具备可分析的数据基础。
3. 形成章节框架，逐章写明：本章要回答的核心问题、需要的证据、主要分析对象和预期结论类型。
4. 为各章列出候选图表及其所需数据，不要求在本阶段把候选图全部生成。
5. 前期调研只求足以确定框架和证据需求，不做后续章节未必使用的全面检索。

#### 1.5.1 创建构建目录

目录结构以 `/data2/deer-flow/skills/custom/patent-navigation-report/merge_md/merge_protocol.md` 为准。

**⚠️ 路径强制约定**：过程和资产路径统一使用 `/mnt/user-data/workspace/patent_navigation/` 绝对路径；正文图片链接统一指向 `/mnt/user-data/workspace/patent_navigation/assets/charts/`。`/mnt/user-data/outputs/` 仅在最终阶段接收交付文件，不得放入过程目录。

#### 1.5.2 创建写作预算

1. 读取 `/data2/deer-flow/skills/custom/patent-navigation-report/references/writing_budget_template.json`。
2. 创建 `/mnt/user-data/workspace/patent_navigation/writing_budget.json`。
3. 按章节重要性分配目标下限，核心专利分析章高于绪论和结论章；各章目标下限合计不得低于报告目标下限。
4. 每章 `body_floor_cjk` 必须等于该章 `body_target_min_cjk` 的 60%。
5. `acceptance_ratio` 固定为 `0.6`，`full_abstract` 固定为 3000—5000 中文字符，`chapter_summary` 固定为 300—500 中文字符。
6. 每章写完正文后运行：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/check_writing_budget.py \
  --budget-file /mnt/user-data/workspace/patent_navigation/writing_budget.json \
  --chapter <章号>
```

未达到该章门槛时不得进入图表和摘要环节，必须先补足实质分析并重新运行检查。

#### 1.5.3 初始化检索记录

1. 读取 `/data2/deer-flow/skills/custom/patent-navigation-report/references/search_strategy_template.md`。
2. 创建 `/mnt/user-data/workspace/patent_navigation/search_log.json`，设置全文唯一的 `data_cutoff`、`analysis_window`、空 `searches` 和空 `patents`。
3. 每章正文开始前，至少追加一条该章检索记录；每个专利数据图表必须引用对应检索 ID。
4. 最终由 `search_log.json` 生成 `/mnt/user-data/outputs/search_strategy.xlsx`，不得手工另造工作簿。
5. 不得记录账号、密码、API 密钥或 Cookie。

#### 1.5.3.1 分章文件与全文摘要来源

- `/mnt/user-data/workspace/patent_navigation/parts/` 只允许逐章三件套：`part_XX_chapterXX.md`、`part_XX_chapterXX_refs.md`、`part_XX_chapterXX_abstract.md`。
- 不得创建 `part_00_abstract.md`、全局摘要副本或其他非分章文件。
- 全文摘要只能从各章 `part_XX_chapterXX_abstract.md` 汇总到 `/mnt/user-data/workspace/patent_navigation/merged/abstracts.md`，再同步到 `/mnt/user-data/workspace/patent_navigation/final/abstract.md`。
- `/mnt/user-data/workspace/patent_navigation/final/abstract.md` 必须包含报告标题和 `# 摘要`，并写入 `/mnt/user-data/workspace/patent_navigation/final/report.md`。

#### 1.5.4 规划五类优先布局图候选

下列五类图是布局图中的最高优先级候选，但不是每篇报告必须全部存在的固定图表。只有在正文分析需要且数据可支撑时，才在本章正文完成后生成；没有数据时不生成，也不建立占位。

| 优先布局图 | 最低数据要求 | 典型用途 |
|---|---|---|
| 产业链鱼骨图 | 上中下游节点，以及与节点相关的技术、产品、主体或项目关系 | 识别强链、弱链、断链和创新卡点 |
| 产业区域分布图 | 可归集到国家、省或市的专利、企业、产业或创新资源数据 | 判断创新与产业空间集聚 |
| 重大项目分布图 | 项目名称、区域，以及投资、状态、时间或技术方向中的可用信息 | 判断项目布局与产业链匹配度 |
| 重点企业（人才）分布图 | 企业、机构或公开人才及其区域/来源信息 | 判断主体集聚、人才供给与协同生态 |
| 产品品牌分布图 | 产品类别，以及与品牌、企业、技术或应用的对应关系 | 判断产品赛道、品牌和专利支撑 |

图表选择发生在每章正文完成之后。某类图若与本章分析问题相关且检索结果确有数据，应优先于普通统计图；若没有数据支撑，则不生成，不得虚构坐标、主体、品牌关系或项目数据。

### 第2步：增量生成正文（先正文，后摘要）

**核心原则：前期调研确定章节框架与证据需求 → 每章定向检索并同步登记 → 完成本章正文 → 根据正文实际内容确定并生成图表 → 提取参考文献 → 生成本章摘要。严禁在全文写作前一次性检索全部数据或提前生成整篇图表。**

### 2.1 章节生成标准化循环（A-B-C-D-E 流程）

对于第1章至最后一章，每一章必须按以下顺序完成：

#### **步骤 A：执行本章定向检索并登记**
*   **A0. 确定本章检索问题**：根据本章要回答的专利态势、区域、主体、技术或政策问题，确定最小必要检索范围。结论性章节可直接引用前章结果。
*   **A1. 先查现成数据**：产业规模、增速、政策、企业营收、市场份额等使用 Web Search 优先寻找权威公开统计，保留来源、年份和统计范围。
*   **A2. 使用专利数据**：专利检索、区域或技术分支统计以及公开资料缺失的数据，使用 `patsnap-search_*` MCP。常用工具为 `patsnap-search_search_patent`、`patsnap-search_field_analysis` 和 `patsnap-search_fetch_patent`。
*   **A3. 强制登记**：将实际查询、完整关键词或语义查询、筛选参数、地域、时间范围、命中数、纳入数、对应正文/图表和检索时间追加到 `search_log.json`。每件实际纳入分析的专利都要进入 `patents`。
*   **A4. 数据不足处理**：公开统计缺失时，基于智慧芽检索结果自行统计并在检索记录中写明口径；仍无法取得的数据不得编造。

#### **步骤 B：完成本章正文**
*   **B0. 正文优先**：先基于本章检索证据完成完整分析正文，不先生成图表，也不建立五类图占位。
*   **B1. 标题层级**：章节标题使用 `# 第X章`，节标题使用 `## X.Y`，子节使用 `### X.Y.Z`，不得跳级或使用四级标题。
*   **B2. 正文无引用**：正文、摘要和图下解释不得出现 `[citation:...]`、参考链接、脚注链接或其他内联来源链接。来源写入检索台账、图表 JSON 和章末参考文献。
*   **B3. 内容边界**：只写主题分析，不写检索流程、图表生成步骤、报告结构、交付说明、标准合规说明或方法论自述。
*   **B4. 章节分隔**：一级章节标题前后保留空行。
*   **B5. 保存正文**：保存为绝对路径 `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX.md`。此时正文中的分析观点、关键数据、比较关系和结论应已确定。
*   **B6. 章节预算门禁**：运行 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/check_writing_budget.py` 检查本章。低于该章预算门槛时必须补写实质内容并重新检查，不得进入步骤 C。
*   **B7. 本章小结**：每章正文末尾统一设置 `## 本章小结`，概括本章核心发现、数据结论和导航含义。

#### **步骤 C：根据正文确定并生成本章图表**

正文完成后才能决定本章需要哪些图表。

*   扫描正文，确认哪些关系确实需要图表表达。
*   五类优先布局图在相关且数据可得时优先，但不作为固定必选数量。
*   按 `/data2/deer-flow/skills/custom/patent-navigation-report/plotting/chart_specification.md` 完成数据、JSON、图片和登记。
*   绘图 JSON 必须包含 `chart_id`、`chart_type`、`title`、`data_source`、`data_cutoff` 和 `source_ids`；`source_ids` 必须回指 `search_log.json`，且对应检索的 `used_for` 必须包含该图表 ID。
*   专利趋势、排名、区域、法律状态和技术分类图必须至少引用一次 `patsnap_mcp` 检索。
*   鱼骨图使用 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_fishbone.py` 从结构化 JSON 渲染，不临时手写鱼骨布局。
*   唯一配置源为 `/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json`。每张图必须先登记 `id`、`number`、`title`、`image`、`data_file`、`data_source`，再运行：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_chart_reference.py \
  --manifest /mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json \
  --chart-id fig_X_X
```

脚本输出固定为“空 alt 图片引用 + 一条含数据来源的题注”。正文不得手工再重复写图题。

#### **步骤 D：提取并保存本章参考文献**
*   从本章检索台账中整理实际使用过的公开来源、数据库和标准文献，按 `/data2/deer-flow/skills/custom/patent-navigation-report/writing_style/guidelines.md` 写成从 `1.` 开始的纯编号列表。
*   正文不建立引用编号或内联链接；参考文献作为独立来源清单保留。
*   保存为绝对路径 `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX_refs.md`；文件只含文献条目，不含标题、分组或说明。

#### **步骤 E：生成并保存本章摘要**

*   在步骤 A、B、C、D 全部完成后，仅基于当前章节正文生成 300–500 字摘要。
*   摘要只含连贯段落，不含章节标题、图片、表格、引用标记或编辑说明。
*   保存为绝对路径 `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX_abstract.md`。

#### 2.2 逐章生成正文（第1章至最后章）

**每次只生成一章**，不得跨章混合生成。

章节顺序与内容结构优先由绝对路径 `/data2/deer-flow/skills/custom/patent-navigation-report/domain_knowledge/{domain_name}/report_outline.md` 定义；领域大纲为空时使用 `/data2/deer-flow/skills/custom/patent-navigation-report/template/report_template.md`。默认采用完整通用大纲，但允许以下受控调整：
- 模板中明确标注为“可选”的章节，可根据报告类型、数据可用性和决策问题省略。
- 可根据目标领域或报告类型增加必要的领域特色章节，例如企业诉讼专题、研发立项评价或人才匹配专题。
- 不得仅为压缩篇幅而删除支撑核心决策链的必要章节；每次增减都应有领域边界、报告用途或数据条件上的明确理由。
- 调整后章节编号必须连续，标题层级不得跳级，并在合并时同步更新正文与目录。
- 合并多个章节正文时，章节之间必须插入空行，保证 Markdown 标题边界清晰。

通用生成要求：
- 必须以 `/mnt/user-data/workspace/patent_navigation/writing_budget.json` 为唯一预算依据；各章目标下限合计不得低于报告目标下限，各章门槛按该章目标下限的 60% 计算。
- 完成单章后立即运行 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/check_writing_budget.py`；低于本章门槛时必须补充专利证据、技术分支、区域对比、主体案例、风险情景和建议。
- 每章摘要必须为 300—500 中文字符；全文摘要必须为 3000—5000 中文字符。
- 每章正文末尾统一设置 `## 本章小结`。


### 第3步：整合输出

所有合并操作必须使用绝对路径，并在 `/mnt/user-data/workspace/patent_navigation/` 下执行。

合并阶段必须读取并严格执行 `/data2/deer-flow/skills/custom/patent-navigation-report/merge_md/merge_protocol.md`。

**核心原则：先分类合并（摘要 / 正文 / 参考文献）→ 生成中间汇总文件 → 再统一合并为最终报告。严禁跨步、跳过中间文件或直接拼接最终报告。**

执行合并前必须确认 `/mnt/user-data/workspace/patent_navigation/parts/`、`/mnt/user-data/workspace/patent_navigation/assets/`、`/mnt/user-data/workspace/patent_navigation/merged/`、`/mnt/user-data/workspace/patent_navigation/final/` 已按协议创建，并且 `/mnt/user-data/workspace/patent_navigation/writing_budget.json` 存在。执行合并后必须生成 `/mnt/user-data/outputs/report.md`、`/mnt/user-data/outputs/abstract.md`、`/mnt/user-data/outputs/refs.md` 和 `/mnt/user-data/outputs/search_strategy.xlsx`，再运行验收脚本。

验收会检查 `search_log.json` 与 `search_strategy.xlsx` 一致、每章都有检索、至少有一次智慧芽 MCP 检索、专利清单无示例或占位记录，并检查图表来源可回溯。


## 特殊注意事项

### 报告内容边界
- 最终 Markdown 的结构为“报告标题 → 摘要 → 正文 → 参考文献”。
- `report.md` 与 `abstract.md` 的第一个非空行均为报告标题，第二个非空行必须直接是 `# 摘要`。
- 报告标题和 `# 摘要` 不得添加数字序号；章标题只保留“第一章”“第二章”等章节序号，不得再叠加 `1`、`1.`、`第一章 1` 等自动前缀。
- 报告标题与 `# 摘要` 之间不得出现副标题、封面元数据表、关键词、项目参数、报告日期或任何说明文字。
- `report.md` 必须实际包含全文摘要正文，不能只交付独立的 `abstract.md` 而让 `report.md` 从第一章开始。
- Markdown 中不得出现 `# 目录`、目录链接列表或其他手写目录内容。
- 最终交付不生成 DOCX，也不要求用户提供 DOCX。
- 报告标题后紧接摘要。不得插入“报告说明”“生成说明”“使用说明”“数据路径”或其他解释性段落。
- 报告正文不得出现生成步骤、脚本名、内部构建路径、校验日志、评估结果或文件复制说明。
- 不写“按照《专利导航指南》的强制要求”“依据国标”“本章采用某分析框架”“从某框架的国标依据看”“形成某逻辑链条”“三张地图叠加”等自我说明。需要交代组织方式时，直接写读者关心的结构，例如“本章依次分析全球竞争格局、中国产业布局、浙江省协同关系和绍兴定位”。
- 正文篇幅始终由 `/mnt/user-data/workspace/patent_navigation/writing_budget.json` 和验收器检查；正文只统计章节正文，不计标题、摘要、参考文献和图表 JSON。

### 全文事实一致性

以下规则适用于所有类型的专利导航，不依赖具体区域、企业或行业：
- 同一企业、机构或区域的专利量、营收、市场份额、增速等事实，在摘要、正文、图表、结论和战略建议中必须使用同一数值和统计口径。
- 使用金额时明确币种、年度、企业范围和合并口径；不得把集团营收、上市公司营收、业务板块营收或未来目标混用。
- 使用区域占比时明确分母，例如“占全国”“占全省”“占本市”；摘要、正文和结论的分母必须一致。
- 全文只使用一个数据截止日期，并在检索策略表、正文、图注、JSON 和 manifest 中保持一致。分析窗口终点与数据截止日期是两个概念。
- 无法确认哪一个数值正确时，不得选择看起来更合理的一个继续扩写；应保留有来源支持的数值，删除无来源数值或标记“待核验”。
- 图中和正文中的企业、区域、指标必须保持同一统计层级。不得把“全球专利量”“在华专利量”“某产品专利量”混在一起比较。

### 篇幅与内容密度
- 用户指定报告篇幅时，该篇幅是正式写作目标。开始逐章写作前必须将总目标分配到各章，并写入绝对路径 `/mnt/user-data/workspace/patent_navigation/writing_budget.json`。
- 聚焦型报告用户要求15—20万字时，全文目标按150,000—200,000中文字符控制；综合型报告按用户要求或200,000字以上控制。
- 验收下限统一为目标下限的 **60%**：聚焦型15万字目标对应90,000中文字符；综合型25万字目标对应150,000中文字符。
- 各章 `body_floor_cjk` 等于本章 `body_target_min_cjk` 的60%。任何章节低于自身门槛都必须补写，不能用其他章节超额字数替代。
- 各章目标下限合计必须不低于报告目标下限；各章门槛合计必须不低于报告验收下限。
- 每章摘要300—500中文字符，全文摘要3000—5000中文字符。
- 参考文献、标题、摘要、图表数据和重复内容不计入正文篇幅。
- 专利全景、区域竞争、细分技术、企业对标、风险和机会等核心章节应配置更高字数；绪论、结论不得为凑字数扩写。
- 章节初稿明显低于预算时，应补充可核验的分析维度，而不是增加“深度分析看”“三证据支撑”“四路径到位”等重复段落。

### 禁止独立成章的内容
- “数据来源与检索策略”“研究方法与数据质量”“研究设计与分析流程”“报告编制说明”“报告结构与使用说明”不得作为独立章节出现。
- 检索式、数据库、时间窗口、去重和去噪口径仅作为独立检索记录保存，最终交付 `/mnt/user-data/outputs/search_strategy.xlsx`。
- 正文如需交代数据口径，可在绪论中设置一个简短子节，通常控制在数段以内；不得复制检索式清单、质量控制流程或检索记录表。

### 专利专属约定
- 使用**专利族**（非单个专利）作为计数单位
- 始终明确统计的是申请还是授权
- **显著标注数据截止时间**，且必须遵守：
  - 全文（正文、图注、JSON `data_cutoff`、第三章「检索截止/数据截止」）统一为同一天
  - 取值优先级：需求文档「数据截止日期」→ `<current_date>`（生成当日）
  - 「时间范围」只描述分析窗口；「数据截止」描述数据新鲜度；二者不得混用
  - 各章截止日必须一致；不得照抄规范、模板或历史报告中的静态日期示例
- 区分申请日与公开日分析

### 图表引用与单一配置源
- 唯一配置源：`/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json`。
- 每个图表条目必须包含 `id`、`number`、`title`、`image`、`data_file`、`data_source`；`image` 和 `data_file` 必须为绝对路径。
- 每个绘图 JSON 必须包含 `chart_id`、`chart_type`、`data_source`、`data_cutoff` 和非空 `source_ids`；不得把“本报告检索分析”或“本报告整理”当作来源。
- 正文图片必须写成 `![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_X_X_name.png)`，alt 必须为空。
- 图片下方只保留一条题注：`*图X-X 标题. 数据来源：来源*`。
- 禁止 `![图X-X 标题](...)` 与下方题注同时重复标题；禁止在图片 alt、题注和图片内部 title 中出现重复图号描述。
- 必须使用 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_chart_reference.py` 从 manifest 生成引用块。
- 图片内部 matplotlib title 只能写描述文字，不得包含“图X-X”。

### 参考文献引用
- 正文和摘要不出现内联引用、参考链接或脚注链接。
- `/mnt/user-data/workspace/patent_navigation/parts/part_XX_chapterXX_refs.md` 保存本章实际使用的来源，正文不需要逐项回链。
- 最终 `/mnt/user-data/outputs/refs.md` 与各章参考文献并集一致，去重后全局重编号。
- 参考文献必须写成 `1. [文献名称](URL或绝对文件路径)`，编号连续。

### 地理递进分析
四级地理分析不可省略——这是专利导航报告的标志性特征：
1. **全球**：建立全球竞争格局
2. **国家**：聚焦目标国家（通常为中国）
3. **省份**：缩小至省份或重点区域
4. **城市/地方**：聚焦报告服务的目标城市

### 政策分析深度
政策章节不是政策文件的简单罗列。每个政策分析必须：
- 映射政策强度随时间的演变
- 通过产出指标评估政策效果
- 跨国比较政策路径差异
- 提炼对目标区域可迁移的经验

### 正文相关内容判定
- 专利态势、技术演进、竞争主体、区域匹配、风险、机会和战略建议属于正文核心内容。
- 检索目的、概念体系、数据清洗流程、质量控制步骤、报告结构、阅读路径、成果包清单、文件复制说明属于过程信息，不进入正式报告。
- 数据来源和截止日期可以用一个简洁小节说明；不要扩展成“研究设计、方法体系、分析流程、研究局限、交付物清单”等独立章节。
- 不得用“从……深度分析看”“值得深入分析”“三证据支撑”“四路径到位”等模板句式重复解释前文。

## 评估

目录结构、合并产物和交付规范的详细定义见 `/data2/deer-flow/skills/custom/patent-navigation-report/merge_md/merge_protocol.md`。最终交付目录只保留：

- `/mnt/user-data/outputs/report.md`
- `/mnt/user-data/outputs/abstract.md`
- `/mnt/user-data/outputs/refs.md`
- `/mnt/user-data/outputs/search_strategy.xlsx`

### 验收命令

具体检查项由 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/validate_report_package.py` 在执行时反馈。

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/validate_report_package.py \
  --build-root /mnt/user-data/workspace/patent_navigation \
  --outputs-root /mnt/user-data/outputs \
  --budget-file /mnt/user-data/workspace/patent_navigation/writing_budget.json
```

验收器失败时必须修复绝对路径、补齐低于预算的章节、完善检索台账、修正图表来源与元数据或清理正文中的方法说明；不得在失败状态下复制交付文件或转换 DOCX。


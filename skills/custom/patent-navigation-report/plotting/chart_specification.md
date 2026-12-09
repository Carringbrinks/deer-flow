# 专利导航报告——图表与可视化规范

本参考资料提供了专利导航报告中所有图表类型的规范，包括每种图表的使用场景、数据要求及格式标准。

---

## 1. 五类优先布局图

以下五类图是布局图中的最高优先级候选，并优先于普通统计图考虑。它们不是固定必选数量；每章正文完成后，只有在本章分析需要且存在可追溯数据时才生成。没有数据支撑或不服务于章节论证时不生成。

**共同数据要求**：
- 每张图的核心元数据为必填：`chart_id`、`chart_type`、`title`、`data_source`、`data_cutoff`、`source_ids`。
- `source_ids` 必须引用 `/mnt/user-data/workspace/patent_navigation/search_log.json` 中存在的检索 ID，且该检索的 `used_for` 包含当前图表 ID。不得写“本报告检索分析”“本报告整理”等自指来源。
- 每张图的完整原始数据、来源、口径、时间、单位和区域编码统一保存为 JSON，不另存 CSV。
- 区域名称统一到同一行政层级和标准名称；说明地图边界版本或地理编码来源。
- 所有图使用同一数据截止日期；跨年度指标注明年份口径。
- 专利图必须标明指标是专利申请量、专利族数量、授权量、有效发明量还是其他口径；不得把不同层级的数量放在同一张图直接比较。
- 专利趋势、排名、区域、法律状态、技术分类等专利统计图必须至少引用一次 `patsnap_mcp` 检索；公开资料提供的产业或市场数据可引用 `web_search` 检索。

**统计图通用质量要求**：
- 类别较多或名称较长时使用横向条形图，按数值降序，并在条端标数值和单位。
- 只在类别本身有语义时使用多色；同一国家、地区或指标跨图保持同一颜色映射。
- 一张图只回答一个核心问题。趋势、构成、排名和关系不要塞进同一坐标系。
- 雷达图最多 8 个维度；每个 0–100 指数必须在 JSON 中给出计算定义和原始指标，不得直接手填“综合分”。
- 决策矩阵必须写明横纵轴、分段阈值和判断方法；专家判断生成的矩阵标注“综合判断”，不能伪装成专利统计。
- 图内 title 只写描述性名称，不包含图号和方法说明。

### 1.1 产业链鱼骨图

**用途**：
- 展示上游原材料与装备、中游制造与关键部件、下游产品与应用场景之间的价值传导。
- 将关键技术、代表企业、专利密集环节和补链/强链/延链机会映射到产业链。

**默认结构**：
- 主骨从左向右依次布置上游、中游、下游，右侧“鱼头”为目标市场、核心产品、区域产业目标或需重点突破的终端应用。
- 主骨上方的刺骨可表示技术支撑、专利壁垒、人才与平台；下方的刺骨可表示重大项目、企业/品牌、原材料与装备约束。
- 每个节点应带可核验的标签；有专利数据时，可用括号或节点大小标注专利族数量、高价值专利数量或代表主体。

**数据要求**：
- 标准 JSON 至少包含 `head` 和 3–8 个 `categories`；每个类别包含 `name`、`side`（`top`/`bottom`）和非空 `items`。
- 每个 `items` 节点至少包含 `name`；有证据时增加 `detail`、`representative_entity`、`patent_family_count`、`data_year` 和 `status`。`status` 使用 `normal`、`strength`、`gap` 或 `bottleneck`。
- 整张图通过顶层 `source_ids` 回溯检索台账。
- 至少覆盖上游、中游、下游三层；无法确认的节点标注“待核验”，不得虚构产业链关系。

**格式标准**：
- 必须使用主骨和上下斜向刺骨，不得用三列纵向流程框冒充鱼骨图。
- 使用 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_fishbone.py` 从 JSON 渲染，不临时手写图形布局。
- 节点和箭头避免交叉遮挡，文字优先横排；单类节点超过 4 个时拆分该类别，不缩小到不可读。
- 用状态颜色区分优势环节、短板/空白、关键卡点和一般节点；图内 title 使用“XX产业链结构与技术支撑”，不得带图号。
- 图后必须解释主导环节、薄弱环节、关键卡点和可进入的强链/补链/延链位置。

渲染命令：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_fishbone.py \
  --input /mnt/user-data/workspace/patent_navigation/assets/data/data_2_3_industry_chain.json \
  --output /mnt/user-data/workspace/patent_navigation/assets/charts/fig_2_3_industry_chain.png
```

### 1.2 产业区域分布图

**用途**：
- 展示专利族、创新主体、产业产值、企业数量或创新平台在目标国家、省、市间的空间分布。
- 支撑全球—国家—省—市的四级地理递进分析。

**数据要求**：
- `region_name`、`region_code`、`region_level`、`metric`、`value`、`unit`、`data_year`、`data_cutoff`、`source_id`、`boundary_version`。
- 指标必须写明是专利族数量、申请量、有效发明量、企业数量、产值还是其他口径；不得把不同指标混在同一色阶中。
- 使用可比口径时，可增加人均、每万人口发明专利拥有量或占比等归一化指标。

**格式标准**：
- 默认使用分级统计地图（choropleth）；地图缺少可用边界时，改用带区域编码的排序气泡图或行政区示意分布图，并在图注说明。
- 使用顺序色阶表示强度，标注 TOP-10 区域或关键目标区域；对同一图内的区域采用统一行政边界版本。
- 图后必须解释集聚中心、薄弱区域、空间梯度及其与产业链环节的关系。

### 1.3 重大项目分布图

**用途**：
- 展示重大项目在区域上的落点、投资强度、建设状态、技术方向和实施时间。
- 识别项目集聚区、产业链补短板项目及潜在创新资源导入点。

**数据要求**：
- `project_name`、`region_name`、`region_code`、`latitude`、`longitude`（如可获得）、`investment`、`investment_unit`、`start_year`、`status`、`technology_direction`、`chain_stage`、`source_id`、`data_year`。
- 只有区县或城市级信息时，不得伪造经纬度和精确点位；应使用城市/区县质心或行政聚合分布，并在图注说明定位精度。
- 项目状态应统一，例如规划、在建、投产、暂停；投资指标必须注明币种、单位和统计口径。

**格式标准**：
- 可使用地图气泡图：位置表示区域，气泡大小表示投资额或项目规模，颜色表示技术方向或建设状态。
- 图例必须解释大小与颜色；标注代表性项目，避免标注重叠。
- 图后必须解释项目是否与产业链关键环节匹配、是否存在项目空档或重复布局。

### 1.4 重点企业（人才）分布图

**用途**：
- 展示重点企业、研发机构、创新平台及核心发明人/团队的空间集聚和协同生态。
- 支撑招商引资、主体培育、人才引进和产学研合作建议。

**数据要求**：
- 企业层：`entity_name`、`entity_type`、`region_name`、`region_code`、`patent_family_count`、`high_value_patent_count`、`main_technology`、`source_id`。
- 人才层：`talent_or_team`、`affiliation`、`region_name`、`region_code`、`patent_family_count`、`core_technology`、`cooperation_scope`、`source_id`。
- 人才数据仅使用公开专业信息，按工作机构或专利发明人地址聚合到城市/区县；不得推断个人住址或披露非必要个人信息。

**格式标准**：
- 企业、机构、人才分别使用不同标记形状或色系；同时展示时使用双层叠加图，必须有图例。
- 点大小可表示专利族数量、重点人才数量或创新平台等级；避免用未定义指数制造“人才排名”。
- 图后必须解释企业—人才—平台的空间耦合、核心节点和供需错配。

### 1.5 产品品牌分布图

**用途**：
- 展示产品类别、品牌、企业、技术分支和典型应用之间的对应关系。
- 识别高价值产品赛道、品牌集中度、企业产品覆盖和专利支撑关系。

**数据要求**：
- `product_category`、`product_or_application`、`brand`、`enterprise`、`chain_stage`、`patent_family_count`、`market_indicator`（如可获得）、`source_id`。
- 品牌与企业的隶属关系须有来源；“品牌未公开”不得强行补全为知名企业。

**格式标准**：
- 默认采用“产品类别 × 品牌/企业”的气泡矩阵或产品—品牌桑基/网络图；需要地域含义且用户明确要求时再使用地图。
- 气泡大小表示专利族、产品数量或其他已定义指标；颜色表示产业链环节、品牌归属或技术方向。
- 图后必须解释产品—品牌—专利的对应强弱、空白赛道和可能的品牌培育方向。

**五类优先布局图使用规则**：
- 五类图不是固定必选数量，正文完成后按分析需要决定是否采用。
- 与本章论证相关且数据可得的优先布局图，应优先于普通统计图。
- 不得为了生成某类图而虚构项目坐标、主体、品牌关系或统计值。
- 某类图没有数据或与本章论证无关时不生成，不建立空白图或装饰性占位图。

---

## 2. 通用分析图表类型目录

### 2.1 折线图

**使用场景**：
- 专利申请量随时间变化趋势
- 技术生命周期发展轨迹
- 多区域趋势比较

**数据要求**：
- X轴：时间（年份或月份）
- Y轴：数量或百分比
- 多条数据系列进行比较

**格式标准**：
- 线条粗细：主要系列2-3px，次要系列1.5px
- 数据标记：仅在关键拐点处显示数据点
- 颜色：各系列使用不同颜色，并配图例
- 标注：直接在图表上添加阶段标签（萌芽期、加速期、爆发期）

---

### 2.2 柱状图

**使用场景**：
- TOP-N申请人排名
- IPC分类号分布
- 区域专利量比较

**数据要求**：
- 分类轴（申请人名称、IPC分类号、区域）
- 数值（专利数量、百分比）

**格式标准**：
- 默认按降序排列
- 在柱上显示数值标签
- 相关图表间使用一致的配色方案
- 为便于阅读，限制显示TOP-10或TOP-20

---

### 2.3 横向柱状图

**使用场景**：
- 申请人名称较长时（提高文本可读性）
- 带有详细标签的比较排名

**格式标准**：
- 从上到下按降序排列
- 必要时截断长标签并加省略号
- 在柱状图末端显示数值标签

---

### 2.4 饼图

**使用场景**：
- 专利类型分布（发明/实用新型/外观设计）
- 申请人类型分布（企业/高校/科研院所）
- 法律状态分布（有效/失效/审查中）

**数据要求**：
- 整体中的组成部分（各部分之和必须为100%）
- 最多限制为5-7个扇区

**格式标准**：
- 显示百分比标签
- 突出显示重要扇区
- 跨报告使用一致的配色映射

---

### 2.5 堆叠柱状图

**使用场景**：
- 时间窗口内的主题占比演变
- 跨区域的多类别比较
- 按区域划分的专利价值等级分布

**数据要求**：
- 每组包含多个类别
- 类别之间应互斥

**格式标准**：
- 每个类别使用不同的颜色
- 包含图例
- 空间允许时在柱上显示总值

---

### 2.6 S型曲线图

**使用场景**：
- 技术生命周期分析
- 创新广度与创新强度映射

**数据要求**：
- X轴：独特申请人数量（创新广度）
- Y轴：专利申请量（创新强度）
- 带有阶段标签的时间序列轨迹

**格式标准**：
- 绘制带有时间标注的轨迹线
- 标记阶段边界（导入期、成长期、成熟期、衰退期）
- 使用箭头指示轨迹方向
- 直接在图表上添加阶段标签

---

### 2.7 热力图

**使用场景**：
- IPC密度矩阵（IPC分组 × 时间段）
- 区域技术聚焦比较
- 技术关联性分析

**数据要求**：
- 两个分类维度
- 数值强度值

**格式标准**：
- 使用顺序颜色标度（浅色→深色）
- 在单元格内包含数值标签
- 添加行合计和列合计

---

### 2.8 雷达图

**使用场景**：
- 多维度的创新能力比较
- 区域竞争力评估

**数据要求**：
- 最多5-8个维度
- 归一化数值（0-100标度）

**格式标准**：
- 使用半透明填充区域
- 按20%间隔显示网格线
- 清晰标注每个维度

---

### 2.9 散点图

**使用场景**：
- 专利数量与质量相关性分析
- 技术集中度与多元化分析
- 创新投入与产出分析

**数据要求**：
- 两个连续变量
- 可选气泡大小表示第三维度

**格式标准**：
- 标注关键数据点
- 若存在相关性，添加趋势线
- 使用颜色编码区分类别

---

### 2.10 网络图

**使用场景**：
- 共同申请人合作网络
- 引文网络
- 技术共现关系

**数据要求**：
- 节点（实体）和边（关系）
- 边权重表示关系强度

**格式标准**：
- 节点大小与中心度成正比
- 边粗细与关系权重成正比
- 按类别对节点进行颜色编码
- 使用力导向布局

---

### 2.11 流向图

**使用场景**：
- 区域间的技术转移
- 专利转让流向
- 跨境许可模式

**数据要求**：
- 源实体和目标实体
- 流量值

**格式标准**：
- 使用带比例的曲线箭头
- 按类别进行颜色编码
- 包含流量值标签

---

### 2.12 统计表

**使用场景**：
- 带有多个指标的TOP-N排名
- 政策文件时间线
- 企业概况摘要

**格式标准**：
- 为便于阅读，行颜色交替显示
- 标题行加粗
- 数字右对齐，文本左对齐
- 表格下方标注来源

---

## 3. 图表编号体系

### 规范
- 图：图X-X（Figure X-X，其中第一个X为章节号）
- 表：表X-X（Table X-X）
- 每章内按顺序编号
- 图表编号必须按正文首次出现顺序递增，不得为了先安排五类布局图而把图2-5放在图2-1之前；如果布局调整导致顺序变化，必须统一重编号

### ⚠️ 关键约束：编号不得进入图表图片本身
- **"图X-X"编号只写在图片下方的唯一题注（caption）中，不进入图片 alt 和图片内部 title。**
- **生成的图表图片文件（PNG/SVG）自身的标题（title）中严禁包含"图X-X"、"图1-1"、"图2-3"等编号标签。**
- **图表图片的 title 只能是纯描述性文字**（如"全球碳纤维专利申请量趋势"），不得带任何编号前缀。
- **正确示例**：
  - 图片文件内的 matplotlib title：`全球碳纤维专利申请量趋势（{TIME_RANGE_START}-{TIME_RANGE_END}）`（年份取需求文档中的分析窗口，勿照抄固定样例年）
  - Markdown 正文中的引用：`![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_7_1_trend.png)`
- **错误示例**：
  - ❌ 图片文件内的 matplotlib title：`图7-1 全球碳纤维专利申请量趋势`（编号进入了图片，禁止）
  - ❌ 题注或 JSON 写死与需求无关的静态日期（必须使用需求文档中的**数据截止日期**；未指定时使用 `<current_date>`）

### 示例
- Markdown 引用：`![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_7_1_trend.png)`
- 图片下方唯一题注：`*图7-1 全球碳纤维专利申请量趋势. 数据来源：智慧芽专利数据库*`
- 图表图片内部 title：`全球碳纤维专利申请量趋势` — 纯描述性文字，无编号

---

## 4. 配色方案标准

### 主色调
| 颜色 | 色值 | 使用场景 |
|------|------|----------|
| 蓝色 | #1E3A8A | 主要数据系列、全球层面 |
| 红色 | #DC2626 | 中国数据系列、突出显示 |
| 绿色 | #16A34A | 增长指标、正面 |
| 橙色 | #EA580C | 警示、差距指标 |
| 紫色 | #7C3AED | 次要数据系列 |
| 灰色 | #6B7280 | 第三级数据、基线 |

### 地理区域配色
| 区域 | 颜色 |
|------|------|
| 全球 | #1E3A8A |
| 中国 | #DC2626 |
| 日本 | #16A34A |
| 美国 | #EA580C |
| 欧洲 | #7C3AED |
| 其他 | #6B7280 |

---

## 5. 图表标注标准

### ⚠️ 核心原则：图表图片与 Markdown 题注分离

图表图片（PNG/SVG）与 Markdown 中的图表引用各有分工，职责严格分离：

| 内容 | 放在哪里 | 说明 |
|------|----------|------|
| 图表 title（描述性标题） | 图表图片内部 | 纯描述文字，如"全球碳纤维专利申请量趋势" |
| 图号/表号（图X-X/表X-X） | Markdown 唯一题注中 | 编号 + 描述 + 数据来源，如 `*图7-1 全球碳纤维专利申请量趋势. 数据来源：智慧芽专利数据库*` |
| 空 alt | Markdown 图片语法中 | 固定写成 `![](绝对图片路径)`，不得重复图题 |
| 坐标轴标签/单位 | 图表图片内部 | X/Y 轴标注 |

### 强制性标注（图表图片内部）
- **图表 title**：纯描述性名称，严禁包含"图X-X"等编号前缀
- **坐标轴标签**：必须带单位
- **图例**：多系列图表必须有图例

### 强制性标注（Markdown 题注中）
- **图号/表号**：使用"图X-X"或"表X-X"格式
- **数据来源**：标注数据出处（例如："数据来源：智慧芽专利数据库"）
- **数据截止日期**：优先采用需求文档中的「数据截止日期」，未指定时使用生成当日 `<current_date>`，格式为 `YYYY-MM-DD`；**禁止**照抄本规范中的静态日期；**禁止**用「时间范围」窗口终点或固定年中日冒充截止日；各章图注截止日必须全文统一

### 可选标注
- 趋势图上的阶段标签
- 关键拐点标记
- 因果解释标注
- 比较基准

---

## 6. 图表位置指南

### 章节内结构
1. 图表应紧跟在首次提及该图段落后放置
2. 图表图片通过 Markdown 图片语法 `![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_X_X_name.png)` 引用，alt 必须为空
3. **图表图片内部的 title 仅为纯描述性文字**（如"全球碳纤维专利申请量趋势"），**不得包含图号/表号**
4. **图号、标题和数据来源只出现在图片下方的一条题注中**，格式固定为 `*图X-X 描述性标题. 数据来源：XXX*`
5. 每个图表后附简要解读文字

### 正文引用格式
- "如图7-1所示，全球碳纤维专利申请量呈现明显的三阶段增长特征。"
- "由图7-1可见，2010年是中国专利申请量的转折点。"
- "这主要得益于国家政策的持续支持和产业资本的加速进入。"

### 图表题注格式（Markdown，在图片下方）
```markdown
![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_7_1_trend.png)

*图7-1 全球碳纤维专利申请量趋势. 数据来源：智慧芽专利数据库*
```

题注中的编号、标题和数据来源必须来自 `/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json`，由 `/data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_chart_reference.py` 生成。

---

## 7. 图表资产保存规范

### 7.1 图表文件保存路径

生成图表时同步保存两类文件，所有路径必须使用以 `/mnt/user-data/` 开头的绝对路径：

**图表图片文件：**
```
/mnt/user-data/workspace/patent_navigation/assets/charts/
├── fig_1_1_title.png
├── fig_1_2_title.png
├── ...
├── fig_5_1_title.png
├── table_2_1_title.png
└── ...
```

**绘图数据文件（只保留 JSON）：**
```
/mnt/user-data/workspace/patent_navigation/assets/data/
├── data_1_1_title.json
├── data_1_2_title.json
├── data_5_1_title.json
└── report_manifest.json         ← 图片与 JSON 的对应清单
```

### 7.2 文件命名规范

- 图表图片：`fig_X_X_brief_title.png` 或 `table_X_X_brief_title.png`
- 数据文件：`data_X_X_brief_title.json`
- 使用英文小写和下划线
- X_X 为图号/表号（如 fig_1_1、table_2_3）

### 7.3 正文引用格式

```markdown
![](/mnt/user-data/workspace/patent_navigation/assets/charts/fig_5_1_trend.png)

*图5-1 全球碳纤维专利申请趋势（{TIME_RANGE_START}-{TIME_RANGE_END}）. 数据来源：智慧芽专利数据库（Patsnap MCP）*
```

**⚠️ 注意**：图号、标题和数据来源只允许出现在下方题注中。图片 alt 必须为空，不得再写 `![图5-1 ...]`。**图表图片文件内部通过 matplotlib 设置的 title 必须仅为描述性文字，严禁包含"图5-1"编号前缀**。即：
- 图片文件内部 title：`全球碳纤维专利申请趋势（{TIME_RANGE_START}-{TIME_RANGE_END}）` ✅（年份来自需求「时间范围」）
- 图片文件内部 title：`图5-1 全球碳纤维专利申请趋势（{TIME_RANGE_START}-{TIME_RANGE_END}）` ❌
- 题注写死与需求无关的静态日期 ❌（须用 `{DATA_CUTOFF}` / 需求文档日期或 `<current_date>`）

### 7.4 数据文件内容要求

每张图只保存一个 JSON 文件，其中同时包含完整数据、字段定义和元信息：
```json
{
  "chart_id": "fig_5_1",
  "title": "全球碳纤维专利申请趋势",
  "chart_type": "line",
  "data_source": "智慧芽专利数据库",
  "data_cutoff": "{DATA_CUTOFF_ISO}",
  "source_ids": ["S03"],
  "x_axis": "年份",
  "y_axis": "专利申请量（件）",
  "series": ["全球", "中国", "日本", "美国"],
  "data": [...]
}
```
其中 `{DATA_CUTOFF_ISO}` 替换为 `YYYY-MM-DD` 格式的实际数据截止日期；优先采用需求文档日期，未指定时使用 `<current_date>`，禁止写死规范示例日期。

`/mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json` 是图表编号、标题、图片绝对路径、JSON 绝对路径和数据来源的**唯一配置源**：

```json
{
  "figures": [
    {
      "id": "fig_5_1",
      "number": "图5-1",
      "title": "全球碳纤维专利申请趋势",
      "image": "/mnt/user-data/workspace/patent_navigation/assets/charts/fig_5_1_trend.png",
      "data_file": "/mnt/user-data/workspace/patent_navigation/assets/data/data_5_1_trend.json",
      "data_source": "智慧芽专利数据库"
    }
  ]
}
```

正文引用块必须由以下命令生成，不得手工分别维护 alt、题注和数据来源：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/render_chart_reference.py \
  --manifest /mnt/user-data/workspace/patent_navigation/assets/data/report_manifest.json \
  --chart-id fig_5_1
```

目录中不得再生成同名 CSV。图表更新后必须同步更新 JSON 和 manifest。

---

## 8. 图表质量检查清单

- [ ] **产业链鱼骨图**：上中下游、节点关系、代表主体/技术和关键瓶颈可读；如缺失，已确认无数据支撑
- [ ] **产业区域分布图**：区域编码、指标口径、地图边界来源和 TOP 区域标注完整；如缺失，已确认无数据支撑
- [ ] **重大项目分布图**：项目位置精度、投资/规模单位、时间、状态和来源清楚；如缺失，已确认无数据支撑
- [ ] **重点企业（人才）分布图**：主体类型、区域、指标和图例可读，人才信息未越界；如缺失，已确认无数据支撑
- [ ] **产品品牌分布图**：产品—品牌—企业关系有来源，未补造品牌归属；如缺失，已确认无数据支撑
- [ ] 图表具有描述性标题（纯描述文字，不含"图X-X"编号）
- [ ] 正文图片 alt 为空，图号、标题和数据来源只出现在一条题注中
- [ ] manifest 是编号、标题、图片、JSON 和数据来源的唯一配置源
- [ ] 正文引用块由 `render_chart_reference.py` 生成，未手工重复图题
- [ ] 坐标轴已标注单位
- [ ] 已标注数据来源名称；题注不包含 Markdown 链接或裸 URL，链接保存在检索台账和参考文献中
- [ ] 正文中已引用图表
- [ ] 图表附有解读文字
- [ ] 颜色符合标准
- [ ] 多系列图表包含图例
- [ ] 图表大小足以清晰阅读
- [ ] 无多余的装饰性元素
- [ ] 图号遵循编号规范（仅在 Markdown 题注中，不在图片内）
- [ ] 图表图片已保存到 `/mnt/user-data/workspace/patent_navigation/assets/charts/`（绝对路径，非相对路径）
- [ ] 绘图数据仅以 JSON 保存到 `/mnt/user-data/workspace/patent_navigation/assets/data/`（绝对路径，非相对路径）
- [ ] 绘图 JSON 含 `chart_id`、`chart_type`、`data_source`、`data_cutoff`、`source_ids`
- [ ] `source_ids` 均存在于 `search_log.json`，并通过 `used_for` 回指当前图表
- [ ] `report_manifest.json` 已登记所有正文图片和对应 JSON
- [ ] 正文中使用 `/mnt/user-data/workspace/patent_navigation/assets/charts/` 绝对路径引用图片，不存在相对路径引用
- [ ] **中文字体配置已执行**：所有中文文本（标题、轴标签、刻度、图例）正确渲染，无方块乱码
- [ ] **图表标题不含图号**：图片文件的 title 仅为纯描述，不含"图X-X"格式的编号

## 9. 中文字体渲染配置（强制）

专利导航报告包含大量中文内容（标题、坐标轴标签、图例、数据标签等），必须正确配置中文字体，否则图表中的所有中文都会显示为方块乱码。

### 9.1 字体选择

优先使用以下中文字体（按优先级排列）：

| 优先级 | 字体名称 | 适用系统 | 安装方式 |
|--------|----------|----------|----------|
| 1 | Noto Sans CJK SC | Linux (通用) | `apt install fonts-noto-cjk` |
| 2 | WenQuanYi Micro Hei | Linux | `apt install fonts-wqy-microhei` |
| 3 | WenQuanYi Zen Hei | Linux | `apt install fonts-wqy-zenhei` |
| 4 | SimHei | Linux/Windows | 通常已安装或手动下载 |
| 5 | Microsoft YaHei | Windows | 通常已安装 |
| 6 | PingFang SC | macOS | 系统自带 |
| 7 | Heiti SC | macOS | 系统自带 |

### 9.2 matplotlib 字体配置（Python 绘图脚本必须执行的初始化代码）

**每份 Python 绘图脚本开头必须**包含以下字体配置代码：

```python
import matplotlib
matplotlib.use('Agg')  # 非交互式后端，避免 GUI 依赖
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os

# === 中文字体配置（强制，不可省略）===
def setup_chinese_font():
    """
    配置 matplotlib 中文字体。按优先级自动检测可用字体。
    必须调用此函数后再进行任何绘图操作。
    """
    # 项目内字体或 PATENT_REPORT_CJK_FONT 优先，便于容器/离线环境复现。
    font_paths = [
        os.environ.get("PATENT_REPORT_CJK_FONT", ""),
        "/mnt/user-data/workspace/patent_navigation/assets/fonts/NotoSansCJKsc-Regular.otf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ]
    for font_path in font_paths:
        if font_path and os.path.isfile(font_path):
            fm.fontManager.addfont(font_path)
            selected_font = fm.FontProperties(fname=font_path).get_name()
            plt.rcParams['font.sans-serif'] = [selected_font, 'DejaVu Sans']
            plt.rcParams['font.family'] = 'sans-serif'
            plt.rcParams['axes.unicode_minus'] = False
            return selected_font

    # 按优先级检测可用中文字体
    candidate_fonts = [
        'Noto Sans CJK SC',
        'WenQuanYi Micro Hei',
        'WenQuanYi Zen Hei',
        'SimHei',
        'Microsoft YaHei',
        'PingFang SC',
        'Heiti SC',
        'AR PL UMing CN',
        'AR PL UKai CN',
    ]

    available_fonts = [f.name for f in fm.fontManager.ttflist]
    selected_font = None

    for font_name in candidate_fonts:
        if font_name in available_fonts:
            selected_font = font_name
            break

    if selected_font is None:
        # 最后兜底：尝试通过通配查找任何可用的 CJK 字体
        cjk_fonts = [f for f in fm.fontManager.ttflist
                     if any(kw in f.name.lower() for kw in ['cjk', 'hei', 'ming', 'song', 'kai', 'fang', 'chinese', 'cn', 'sc'])]
        if cjk_fonts:
            selected_font = cjk_fonts[0].name
        else:
            raise RuntimeError(
                "未找到任何可用的中文字体！"
                "请执行: sudo apt install fonts-noto-cjk fonts-wqy-microhei"
            )

    plt.rcParams['font.sans-serif'] = [selected_font, 'DejaVu Sans']
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号 '-' 显示为方块的问题
    plt.rcParams['mathtext.default'] = 'regular'  # 数学文本使用常规字体

    print(f"[字体配置] 使用中文字体: {selected_font}")
    return selected_font

# 在脚本开始处调用
FONT_NAME = setup_chinese_font()
```

## 绘图技巧

- 具体的绘图技巧可以参考chart-visualization技能

---

## ⚠️ 强约束：图表生成不可跳过

本文件在 SKILL.md 的**步骤 C** 中、正文完成后被加载执行。以下规则为强制约束，不得违反：

1. **已保留的占位符必须落实**：正文中每个 `![](/mnt/user-data/workspace/patent_navigation/assets/charts/...)` 引用都必须在磁盘上生成对应真实图片。若数据不足，应取消该图或改用可支持的图表，不得保留指向不存在文件的占位符。
2. **生成后必须验证**：每生成一个图表，立即用文件系统操作确认文件存在且大小 > 0。不满足则重新生成。
3. **验证通过前阻断后续步骤**：本章已插入的图表文件全部通过存在性验证之前，严禁进入步骤 D（参考文献提取）。没有采用图表的章节不受此条约束。
4. **严禁以下借口跳过图表生成**：
   - ❌ 数据不足仍保留图表占位符，却生成空白图或虚构数据
   - ❌ 用户明确要求某类图，却用无关图表冒充
   - ❌ "先生成占位图，后续再补" → 必须在本步骤内完成最终图表
   - ❌ 已列入正文并有真实数据的图表，随意省略
5. **数据真实性**：绘图数据必须来源于专利检索结果、统计资料或可追溯的产业/项目/企业/人才/品牌数据，严禁凭空编造。
6. **图表 title 禁止包含图号**：生成的图表图片（PNG/SVG）自身的 title 严禁包含"图X-X"、"图1-1"等编号。编号仅存在于 Markdown 题注中。违反此规则必须重新生成图表。
7. **中文字体必须配置**：每份 Python 绘图脚本必须执行本文档第 9 节规定的字体配置代码。生成的图表中所有中文必须正确渲染，不得出现方块乱码。违反此规则必须修复字体配置后重新生成。
8. **五类布局图优先但非必需**：产业链鱼骨图、产业区域分布图、重大项目分布图、重点企业（人才）分布图和产品品牌分布图是候选布局图的最高优先级。只有正文需要且数据可得时才生成；没有数据时不生成。
9. **绘图数据仅保存 JSON**：每张图都要有可复现的 JSON 数据和 `report_manifest.json` 登记，不得用 CSV、图片文件或自然语言替代结构化数据。

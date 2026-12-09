# 专利导航检索与数据台账

唯一过程台账为 `/mnt/user-data/workspace/patent_navigation/search_log.json`。最终 Excel 必须由该 JSON 生成：

```bash
python3 /data2/deer-flow/skills/custom/patent-navigation-report/scripts/build_search_strategy_xlsx.py \
  --input /mnt/user-data/workspace/patent_navigation/search_log.json \
  --output /mnt/user-data/workspace/patent_navigation/final/search_strategy.xlsx
```

每章开始写作前，先把该章检索追加到 `searches`；每次实际纳入分析或图表的专利追加到 `patents`。`searches[].used_for` 必须写明章节小节或图表 ID，`patents[].search_id` 必须回指检索记录。

## 数据源选择

1. 产业规模、增速、政策、企业营收、市场份额等已有统计，优先使用 Web Search 找到的权威公开口径，并保留来源名称、URL、年份和统计范围。
2. 专利数据，以及公开资料无法提供的区域、时间、技术分支统计，使用智慧芽 MCP。通常优先调用 `patsnap-search_search_patent`；需要趋势、分布、排名或交叉统计时，先确认参数，再使用 `patsnap-search_field_analysis`；需要核验单件专利时使用 `patsnap-search_fetch_patent`。
3. 不得把估算值包装成检索结果。无法取得正式统计时，在检索记录中写明“自行统计”，并记录专利查询口径、命中总数和纳入专利。

## JSON 结构

```json
{
  "data_cutoff": "2026-11-24",
  "analysis_window": "2005-2026",
  "searches": [
    {
      "id": "S01",
      "chapter": 3,
      "purpose": "全球固态电池专利趋势",
      "kind": "patsnap_mcp",
      "tool": "patsnap-search_search_patent",
      "query": "semantic_query=固态电池；keywords=[]",
      "filters": {
        "jurisdiction": "全球",
        "application_date": "2005-01-01..2026-11-24"
      },
      "region": "全球",
      "time_range": "2005-2026",
      "hit_count": 27160,
      "returned_count": 1,
      "used_for": ["3.1", "fig_3_1"],
      "retrieved_at": "2026-11-26T08:00:00Z",
      "notes": "按语义检索并纳入 1 件代表专利"
    }
  ],
  "patents": [
    {
      "id": "P01",
      "search_id": "S01",
      "family_id": "F01",
      "patent_number": "US20140227606A1",
      "title": "All solid state battery and method for producing same",
      "assignee": "TOYOTA JIDOSHA KABUSHIKI KAISHA",
      "application_date": "2011-09-30",
      "publication_date": "2014-08-14",
      "legal_status": "inactive",
      "ipc": "H01M10/0562",
      "jurisdiction": "US",
      "used_for": ["3.1"],
      "inclusion_reason": "用于说明早期界面稳定性技术路线"
    }
  ]
}
```

## 记录规则

- `kind` 只使用 `web_search`、`patsnap_mcp` 或 `database`。
- `query` 必须保存实际使用的关键词、语义查询、Boolean 检索式，不能只写“专利检索”。
- `filters` 无额外筛选时写 `"未设置"`，有筛选时保存完整 JSON 对象。
- `hit_count` 填平台返回的总命中数；平台不提供时写“未披露”，不得留空。
- `returned_count` 是本条检索下实际纳入本报告分析并逐件登记到 `patents` 的记录数。每条 Patsnap MCP 检索的该数值必须与关联专利行数一致。
- 每个实际用于正文、图表或结论的专利都要逐件记录；示例号、占位号、“逐项核验后补充”不得进入最终 Excel。
- `data_cutoff` 全文唯一；图表 JSON、Excel 和图注必须使用同一天。
- 不记录账号、密码、API 密钥、Cookie 或其他敏感凭据。

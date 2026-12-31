# 写作规范（AI 必读）

本页是 [AGENTS.md](https://github.com/kongchaolaohei/investing-note/blob/main/AGENTS.md) §3/§4 的细则。新建任何文件前，先从 `docs/templates/` 复制对应模板。

## 1. 词典词条（entry）

**位置**：`docs/knowledge/<market>/<category>/<slug>.md`

- `<market>`：`a-shares` / `hk-stocks` / `shared`
- `<slug>`：小写英文 + 连字符，如 `balance-sheet.md`、`roe.md`

**front-matter schema**（字段全部保留，缺省写 `[]` / `null`）：

```yaml
---
title: 资产负债表          # 词条中文名（必填）
market: A股                # A股 | 港股 | 通用
category: 财务报表          # 阅读分类，另有会计科目、财务指标等
tags: [财报, 三大表]       # 小写中文标签，用于交叉检索
created: 2026-10-05        # 词条创建日
updated: 2026-10-05        # 最近一次实质更新日
source_qa: []              # 催生/更新过本词条的答疑笔记相对路径（docs 内相对 docs/）
---
```

**正文结构**（H2 顺序固定，无内容的小节写"待补充"而非删除）：

1. `## 是什么` —— 一句话定义 + 通俗解释
2. `## 怎么来的 / 在财报哪里看` —— 数据出处：哪张报表哪个科目，或计算公式
3. `## 关键科目 / 关键要点` —— 拆解核心构成
4. `## 分析视角` —— 看这个指标时常见的问题与陷阱
5. `## 相关词条` —— 相对链接列表
6. `## 相关答疑` —— 保留模板内的同步标记，按答疑的 related_entries 自动汇总

## 2. 答疑笔记（qa）

**位置**：`docs/qa/YYYY-MM/YYYY-MM-DD-<slug>.md`，slug 用简短英文（如 `china-foods-gross-margin.md`）。

**front-matter schema**：

```yaml
---
title: 中国食品桶装水业务毛利率为什么高于整体？
date: 2026-10-05
market: 港股              # A股 | 港股 | 通用
related_entries:          # 涉及/新建的词条（docs 内相对路径）
  - knowledge/hk-stocks/statements/income-statement.md
related_companies: [中国食品]  # 公司研究目录名，无则填 []
related_filings: []       # 涉及的财报档案路径
status: 已归档
---
```

**正文结构**：`## 问题` → `## 结论`（先给答案）→ `## 分析` → `## 延伸`（可选）→ `## 关联资料`（自动汇总）。

## 3. 链接规则

- 站内链接一律**相对路径**（同目录 `./balance-sheet.md`，跨目录 `../../filings/中国食品/xxx.pdf`）。
- PDF 用相对链接直链，文件名保持原始名称（可含中文）。
- 不使用绝对站址 `https://...` 做站内链接（本地预览会断）。

## 4. 标签体系

少量、稳定、中文小写。当前约定集合（可增补，增补时更新本节）：

- 报表类：`三大表`、`财报`、`披露规则`
- 指标类：`盈利指标`、`估值指标`、`偿债指标`、`营运指标`、`现金流`
- 场景类：`分红`、`并购`、`审计`、`风险提示`

## 5. 公司研究与年报

- 从 `docs/templates/company-template.md` 复制出 `docs/companies/公司中文名/index.md`。标题和目录名一致，股票代码加引号。逐项回答[九项研究问题](../companies/index.md)，核查资料截至何日、结论有哪些局限。管理层出现已证实的严重劣迹时一票否决，不以价格或综合评分抵消。
- `veto` 填“已触发”“待核实”或“本次未发现”，正文与索引结论一致。查明事实前避免对企业或个人作定性指控。公开站点不得写入个人账户、持仓、交易或未公开信息。
- 原件放到 `docs/filings/公司中文名/`，超过 50 MB 先确认。阅读笔记从 `report-template.md` 复制到 `docs/companies/公司中文名/reports/年份-annual.md`。填好公司名、期末日和相对 docs 的 PDF 路径。保留历史时点与原始单位，跨期判断更新到公司主页。
- 公司相关答疑填写 `related_companies`，引用原件填写 `related_filings`。新公司尚无研究页时，可先只关联原件，建页后补录公司。
- `related_entries` 表示阅读关联，`source_qa` 仅记录促成创建或实质更新的答疑。正文中引用的词条可以多于更新的词条。

## 6. 索引与导航

全库按主题查重，跨市场共同定义优先放在 shared。历史文件沿用原路径以保持网址稳定，按 `category` 聚合报表、科目和指标。新建索引页可从 `index-template.md` 开始。

1. 新增页面在 `mkdocs.yml` 的 nav 中登记一次，答疑按年月分组。同日答疑在导航中较新的放在前面。
2. 运行 `python scripts/sync.py`。仅替换成对的 `<!-- sync -->` 和 `<!-- /sync -->` 之间的内容。手写分析放在标记外。
3. 核对首页最近十条、字典总表和各市场索引、公司与档案入口、答疑索引及双向链接。财报阅读要点放在独立报告页，档案索引链接至该页。
4. 提交前运行 `python scripts/sync.py --check` 及 `mkdocs build --strict`。前者检查导航、元数据引用和索引是否过期，后者验证站点构建。两项通过后再提交。

# investing-note · 投资笔记

个人投资学习知识库：按财务主题和市场查词条，按公司跟踪商业模式、治理与估值，按时间回看答疑。

- 🌐 **在线站点**：<https://kongchaolaohei.github.io/investing-note/>
- [**公司研究**](docs/companies/index.md)：九项研究方法、管理层一票否决与考虑债务的价格分析
- 📖 **知识字典**：每个指标 / 报表 / 概念一个词条——是什么、在财报哪里看、怎么算、由哪次提问催生
- 💬 **答疑笔记**：每次提问的完整归档，按时间倒序索引
- 📎 **财报档案**：年报、业绩公告等 PDF 原文件，站点内直接下载

## 这个仓库如何运作

```
你提问（任何设备、任何 AI 助手）
   │
   ▼
AI 按 AGENTS.md 的流程：写答疑笔记 → 新建/更新词典词条 → 更新索引
   │
   ▼
git push 到 main
   │
   ▼
GitHub Actions 自动构建（MkDocs Material）→ 2~3 分钟后站点更新
```

任何 AI 助手（或人类协作者）接手本仓库，**请先阅读 [AGENTS.md](AGENTS.md)**。

## 目录结构

```
├── AGENTS.md               # AI 协作总纲（接手必读）
├── mkdocs.yml              # 站点配置（导航 + 中文搜索）
├── requirements.txt        # 构建依赖
├── .github/workflows/      # 自动部署工作流
└── docs/
    ├── index.md            # 站点首页
    ├── guide/              # 使用指南与写作规范
    ├── templates/          # 词条、答疑、公司和报告等模板（新建文件必须从此复制）
    ├── knowledge/          # 知识字典：shared 通用 / a-shares A股 / hk-stocks 港股
    ├── companies/               # 公司研究与历年财报阅读笔记
    ├── qa/                 # 答疑笔记（按年月归档）
    └── filings/            # 财报 PDF 档案 + 下载及速读索引
```

## 本地预览

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/sync.py --check  # 检查索引与导航
mkdocs serve          # 打开 http://127.0.0.1:8000
```

详见 [docs/guide/local-preview.md](docs/guide/local-preview.md)。

新增页面先登记 `mkdocs.yml` 导航，再运行 `python scripts/sync.py` 更新 Markdown 索引和互链。提交前检查 `python scripts/sync.py --check` 和 `mkdocs build --strict`。详见[写作规范](docs/guide/conventions.md)。

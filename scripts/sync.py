"""从页面元数据同步索引和互链。--check 只读，供提交前检查。"""
import argparse
import os
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
START, END = "<!-- sync -->", "<!-- /sync -->"
MARKETS = {"港股": "hk-stocks", "A股": "a-shares", "通用": "shared"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def nav_paths(nodes):
    for node in nodes:
        if isinstance(node, str):
            yield node
        else:
            for children in node.values():
                if isinstance(children, list):
                    yield from nav_paths(children)
                else:
                    yield children


def main(check):
    pages = {p.relative_to(DOCS).as_posix(): p.read_text(encoding="utf-8")
             for p in sorted(DOCS.rglob("*.md")) if "templates" not in p.parts}
    nav = list(nav_paths(yaml.safe_load((ROOT / "mkdocs.yml").read_text())["nav"]))
    require(len(nav) == len(set(nav)), "导航有重复登记")
    require(set(nav) == pages.keys(), f"页面与导航不匹配：{set(nav) ^ pages.keys()}")
    data = {p: yaml.safe_load(pages[p].split("---\n", 2)[1])
            for p in nav if pages[p].startswith("---\n")}
    entries = [p for p in data if p.startswith("knowledge/")]
    questions = [p for p in data if p.startswith("qa/")]
    questions.sort(key=lambda p: str(data[p]["date"]), reverse=True)
    firms = {data[p]["title"]: p for p in data if p.startswith("companies/") and p.endswith("/index.md")}
    reports = [p for p in data if p.startswith("companies/") and "/reports/" in p]
    reports.sort(key=lambda p: str(data[p]["period"]), reverse=True)
    pdfs = {p.relative_to(DOCS).as_posix() for p in (DOCS / "filings").rglob("*.pdf")}
    for p in nav:
        if re.fullmatch("companies/[^/]+/index.md", p):
            require(p in firms.values(), f"{p} 公司名称重复或缺少元数据")
        if p.startswith(("qa/", "companies/", "knowledge/")) and not p.endswith("/index.md"):
            require(p in data, f"{p} 缺少元数据")
    for p, m in data.items():
        require(m["market"] in MARKETS, f"{p} 市场错误")
        for key, valid in [("source_qa", questions), ("related_entries", entries),
                           ("related_companies", firms), ("related_filings", pdfs)]:
            for target in m.get(key, []):
                require(target in valid, f"{p} 的 {key} 引用了未知对象 {target}")
    for q in questions:
        date = str(data[q]["date"])
        require(q.startswith(f"qa/{date[:7]}/{date}-"), f"{q} 与答疑日期不符")
    for name, p in firms.items():
        require(p == f"companies/{name}/index.md", f"{p} 名称不匹配")
        sections = re.findall(r"^## (\d+)\. ", pages[p], re.MULTILINE)
        require(sections == list("123456789"), f"{p} 应逐项完成九项检查")
        require(data[p]["veto"] in ("已触发", "待核实", "本次未发现"), f"{p} 否决状态不明确")
    for p in reports:
        m = data[p]
        require(m["company"] in firms and p.startswith(f"companies/{m['company']}/reports/"),
                f"{p} 公司不匹配")
        require(m["filing"] in pdfs and m["filing"].startswith(f"filings/{m['company']}/"),
                f"{p} 原件缺失或所属公司不符")
    for e in entries:
        for q in data[e]["source_qa"]:
            require(e in data[q]["related_entries"], f"{q} 未关联来源词条 {e}")

    changes = {}

    def put(p, content):
        text = pages[p]
        require(text.count(START) == text.count(END) == 1 and text.index(START) < text.index(END),
                f"{p} 需要一对索引标记")
        new = text.split(START)[0] + START + "\n\n" + content.strip() + "\n\n" + END + text.split(END)[1]
        if new != text:
            changes[p] = new

    def link(p, target, label=None):
        name = label or data[target]["title"]
        return f"[{name.replace('|', '&#124;')}]({os.path.relpath(target, os.path.dirname(p) or '.').replace(os.sep, '/')})"

    def links(p, targets):
        return "、".join(link(p, t) for t in targets) or "—"

    def qa_list(p, qs):
        return "\n".join(f"- {data[q]['date']} · {link(p, q)}" for q in qs) or "暂无关联答疑。"

    for market in [None, *MARKETS]:
        p = f"knowledge/{MARKETS[market]}/index.md" if market else "knowledge/index.md"
        selected = [e for e in entries if not market or data[e]["market"] == market]
        parts = []
        for cat in dict.fromkeys(data[e]["category"] for e in selected):
            parts += [f"## {cat}", "", "| 词条 | 市场 | 最近更新 |", "|---|---|---|"]
            for e in selected:
                if data[e]["category"] == cat:
                    parts.append(f"| {link(p, e)} | {data[e]['market']} | {data[e]['updated']} |")
            parts.append("")
        put(p, "\n".join(parts) or "暂无独立词条。")
    for p in entries:
        qs = [q for q in questions if p in data[q]["related_entries"]]
        body = qa_list(p, qs)
        related = [f for f in firms.values() if p in data[f]["related_entries"]]
        if related:
            body += "\n\n公司案例 · " + links(p, related)
        put(p, body)

    p = "qa/index.md"
    rows = ["| 日期 | 问题 | 市场 | 涉及词条 |", "|---|---|---|---|"]
    for q in questions:
        m = data[q]
        rows.append(f"| {m['date']} | {link(p, q)} | {m['market']} | {links(p, m['related_entries'])} |")
        refs = []
        if m["related_entries"]:
            refs.append("相关词条 · " + links(q, m["related_entries"]))
        if m.get("related_companies"):
            refs.append("公司研究 · " + links(q, [firms[n] for n in m["related_companies"]]))
        for pdf in m["related_filings"]:
            refs.append("财报原件 · " + link(q, pdf, Path(pdf).name))
        put(q, "\n\n".join(refs) or "暂无关联资料。")
    put(p, "\n".join(rows))

    p = "companies/index.md"
    rows = ["| 公司 | 细分行业 | 管理层否决检查 | 最新报告 |", "|---|---|---|---|"]
    for name, f in firms.items():
        m = data[f]
        rs = [r for r in reports if data[r]["company"] == name]
        qs = [q for q in questions if name in data[q].get("related_companies", [])]
        rows.append(f"| {link(p, f)} · {m['ticker']} | {m['industry']} | {m['veto']} | {links(p, rs[:1])} |")
        put(f, f"**报告速读**　{links(f, rs)}\n\n**关联词条**　{links(f, m['related_entries'])}\n\n{qa_list(f, qs)}")
    put(p, "\n".join(rows))

    p = "filings/index.md"
    rows = ["| 公司 | 财报原件 | 阅读笔记 |", "|---|---|---|"]
    for r in reports:
        pdf = data[r]["filing"]
        qs = [q for q in questions if pdf in data[q]["related_filings"]]
        put(r, link(r, pdf, Path(pdf).name) + "\n\n" + qa_list(r, qs))
    by_pdf = {data[r]["filing"]: r for r in reports}
    require(len(by_pdf) == len(reports), "同一份原件对应多篇速读")
    for pdf in [*by_pdf, *sorted(pdfs - by_pdf.keys())]:
        name = Path(pdf).parent.name
        company = link(p, firms[name]) if name in firms else name
        note = link(p, by_pdf[pdf]) if pdf in by_pdf else "—"
        rows.append(f"| {company} | {link(p, pdf, Path(pdf).name)} | {note} |")
    put(p, "\n".join(rows))

    recent = [(str(data[q]["date"]), "答疑", q) for q in questions]
    recent += [(str(data[t]["updated"]), data[t]["category"], t)
               for t in [*firms.values(), *reports, *entries]]
    recent.sort(key=lambda item: item[0], reverse=True)
    put("index.md", "\n".join(f"- {date} · {kind} · {link('index.md', t)}" for date, kind, t in recent[:10]))
    require(not (changes and check), "索引待同步：" + "、".join(changes))
    for p, content in changes.items():
        (DOCS / p).write_text(content, encoding="utf-8")
    print(f"{len(pages)} 页，{len(entries)} 个词条，{len(questions)} 篇答疑，{len(firms)} 家公司，更新 {len(changes)} 页")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅核对，不写入")
    main(parser.parse_args().check)

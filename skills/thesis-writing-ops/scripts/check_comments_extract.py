# -*- coding: utf-8 -*-
"""check_comments_extract.py — 批注提取 → 意见台账（批次B③）

把 docx 里的审阅批注提取成结构化「意见台账」（Markdown 表 + JSON），供逐条处置：
  id | 批注人 | 日期 | 锚定正文 | 批注意见 | 所在段落号
判据：
  - 锚定文本 = commentRangeStart(id) 与 commentRangeEnd(id) 之间的 w:t 拼接；
    无 range（只有 commentReference）时锚定列记「（未锚定，仅引用点）」。
  - 批注正文 = python-docx Document.comments（含多段拼接）。
  - 重复批注（同作者+同锚定+同文本）合并计数，记 first 只一行，加 (×n)。
退出码契约：0=提取成功（有或无批注都算，台账已写出） 1=参数错误（--to 未给且非 stdout？
  ——不：stdout 也合法。1 只在「批注部件存在但 XML 破损解析失败」时用）
  2=输入不可用（不存在/非 docx/无 comments 部件视为 0 条批注正常处理，不算 2）
  3=缺依赖（python-docx 1.2+ 或 lxml 不可用）
只读输入；--to 指定台账输出路径（.md/.json 双写）。--json 时 stdout 打 JSON。
无批注不算失败：EXIT 0 + 台账写「（无批注）」。

用法：python check_comments_extract.py <file.docx> [--to 台账路径前缀] [--json] [--quiet]
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3


def _deps():
    try:
        from docx import Document  # noqa: F401
        import lxml.etree  # noqa: F401
        return None
    except ImportError as e:
        return str(e)


def _para_index_of_anchor(docxml, cid: int) -> int:
    """批注所在段落号 = commentRangeStart（或 commentReference）在 body 里第几个 w:p。"""
    body = docxml.find(f"{{{W}}}body")
    if body is None:
        return -1
    paras = body.findall(f"{{{W}}}p")
    for pi, p in enumerate(paras):
        for el in p.iter():
            tag = etree_Q(el)
            if tag in ("commentRangeStart", "commentRangeEnd", "commentReference"):
                if el.get(f"{{{W}}}id") == str(cid):
                    return pi
    return -1


def etree_Q(el):
    from lxml import etree as _e
    return _e.QName(el).localname


def _anchored_text(docxml, cid: int) -> str:
    body = docxml.find(f"{{{W}}}body")
    if body is None:
        return ""
    texts, in_range = [], False
    found = False
    for el in body.iter():
        tag = etree_Q(el)
        if tag == "commentRangeStart" and el.get(f"{{{W}}}id") == str(cid):
            in_range, found = True, True
        elif tag == "commentRangeEnd" and el.get(f"{{{W}}}id") == str(cid):
            in_range = False
        elif tag == "t" and in_range:
            texts.append(el.text or "")
    return "".join(texts) if found else ""


def extract(path: Path) -> dict:
    from docx import Document

    has_part = False
    docxml = None
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            has_part = "word/comments.xml" in names
            docxml = __import__("lxml.etree", fromlist=["etree"]).fromstring(
                zf.read("word/document.xml"))
    except zipfile.BadZipFile:
        raise ValueError(f"not a valid docx: {path}")

    comments = []
    if has_part:
        d = Document(str(path))
        for c in d.comments:
            ts = getattr(c, "timestamp", None)
            comments.append({
                "id": str(c.comment_id),
                "author": c.author or "",
                "date": ts.strftime("%Y-%m-%d %H:%M") if ts else "",
                "text": (c.text or "").strip(),
            })

    rows = []
    for c in comments:
        anchor = _anchored_text(docxml, c["id"])
        para = _para_index_of_anchor(docxml, c["id"])
        rows.append({**c, "anchor": anchor, "para": para})

    # 重复合并：同作者+同文本+同锚定
    merged = []
    for r in rows:
        for m in merged:
            if (m["author"], m["text"], m["anchor"]) == (r["author"], r["text"], r["anchor"]):
                m["_count"] += 1
                break
        else:
            merged.append({**r, "_count": 1})

    return {"source": str(path), "comment_part": has_part,
            "total": len(rows), "unique": len(merged), "rows": merged}


def write_ledger(result: dict, md_path: Path, json_path: Path) -> None:
    lines = ["# 审阅意见台账", "",
             f"- 来源：{result['source']}",
             f"- 批注部件：{'有' if result['comment_part'] else '无（未检出 word/comments.xml）'}",
             f"- 批注总数：{result['total']}  去重后：{result['unique']}",
             "",
             "| # | 批注人 | 日期 | 段落 | 锚定正文 | 批注意见 | 处置 |",
             "|---|--------|------|------|----------|----------|------|"]
    if not result["rows"]:
        lines.append("| - | - | - | - | （无批注） | - | - |")
    for i, r in enumerate(result["rows"], 1):
        cnt = f" (×{r['_count']})" if r["_count"] > 1 else ""
        anchor = r["anchor"][:30] + ("…" if len(r["anchor"]) > 30 else "")
        text = r["text"].replace("\n", " ")[:50] + ("…" if len(r["text"]) > 50 else "")
        lines.append(f"| {i}{cnt} | {r['author']} | {r['date']} | {r['para']} "
                     f"| {anchor or '（未锚定）'} | {text or '（空批注）'} | 待处置 |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="批注提取→意见台账（判据：commentRangeStart/End 锚定 + python-docx comments）")
    ap.add_argument("input_path", type=Path)
    ap.add_argument("--to", dest="to", type=Path, default=None,
                    help="台账输出路径前缀（生成 <to>.md 与 <to>.json）；缺省写到输入旁 _comment-ledger")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    err = _deps()
    if err:
        print(f"[no-dep] python-docx/lxml 不可用：{err}", file=sys.stderr)
        return EXIT_NO_DEP

    src = args.input_path
    if not src.exists() or not src.is_file() or src.suffix.lower() != ".docx":
        print(f"[not-run] 输入不可用：{src}", file=sys.stderr)
        return EXIT_NOT_RUN

    try:
        result = extract(src)
    except ValueError as e:
        print(f"[not-run] {e}", file=sys.stderr)
        return EXIT_NOT_RUN
    except Exception as e:
        print(f"[fail] 批注部件解析失败：{type(e).__name__}: {e}", file=sys.stderr)
        return EXIT_FAIL

    if args.to:
        base = args.to
    else:
        base = src.with_name(src.stem + "_comment-ledger")
    write_ledger(result, base.with_suffix(".md"), base.with_suffix(".json"))

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif not args.quiet:
        print(f"input: {src}")
        print(f"comments: {result['total']}  unique: {result['unique']}")
        print(f"ledger: {base}.md / {base}.json")
        for i, r in enumerate(result["rows"], 1):
            cnt = f" (×{r['_count']})" if r["_count"] > 1 else ""
            print(f"#{i}{cnt} [{r['author']}] {r['text'][:40]} ← 锚定: {r['anchor'][:30] or '（未锚定）'}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

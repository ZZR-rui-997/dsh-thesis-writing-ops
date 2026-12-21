# -*- coding: utf-8 -*-
"""check_citation_order.py — GB/T 7714 顺序编码制核对（批次A④）

解析底座：absorbed/zotdocx/analyze.py（MIT，github.com/HbS66-pro/zotdocx）
——吸收本体：fldChar 栈配对、域内/域外编号提取（NUM_RE）、段落语境分类。
判据（Argus 清单，AGPL 项目只借判据不借码，出处 tool-gap-research/report-citation-tools.md）：
  1. first_appearance：编号必须按首次出现顺序递增（1,2,3…），不得乱序/跳号
  2. orphan：文末参考文献表条目数 ≥ 已见最大编号（条目未被引不算错，只提示）
  3. duplicate_first：同一编号的「首次出现」只能有一次（结构上被 rule 1 覆盖——
     sequence 检查已要求首现严格递增，重复首现必乱序；实现未单列，见 :119 注释）
判读仅针对顺序编码制（正文 [n] 方括号）。著者-出版年制不在本工具范围。
退出码契约：0=通过 1=FAIL 2=输入不可用 3=缺依赖（check_writing.py:42 家族约定）
只读。--json 机器可读。

用法：python check_citation_order.py <file.docx> [--json] [--quiet]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYZE_PATH = HERE / "absorbed" / "zotdocx" / "analyze.py"

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3

# 参考文献表条目形如 [1] 作者… 或 1. 作者…（GB/T 7714 顺序编码制常见两式）
BIB_ENTRY_RE = None  # 延迟编译（依赖 analyze 的导入成功）


def _load_analyze():
    if not ANALYZE_PATH.exists():
        print(f"[no-dep] analyze layer missing: {ANALYZE_PATH}", file=sys.stderr)
        return None
    try:
        spec = importlib.util.spec_from_file_location("zotdocx_analyze", ANALYZE_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except ImportError as e:
        print(f"[no-dep] analyze import failed (missing lxml?): {e}", file=sys.stderr)
        return None


def _bib_entries(doc, mod) -> list[dict]:
    """参考文献表段落 → [{para, num, text}]。编号取段首 [n] 或 n. 形式。"""
    import re
    entries = []
    biblio_started = False
    for i, (txt, ctx) in enumerate(zip(doc.para_text, doc.para_ctx)):
        if ctx != "biblio":
            continue
        if not biblio_started:
            biblio_started = True
            if mod.BIBLIO_HEAD_RE.match(txt):
                continue  # 「参考文献」标题行本身不是条目
        m = re.match(r"^\s*[\[（(]?(\d{1,3})[\]）).,，]?\s*\S", txt)
        if m:
            entries.append({"para": i, "num": int(m.group(1)), "text": txt[:80]})
    return entries


def check(doc, mod) -> dict:
    """核心判读：首现顺序 + 重复首现 + 文献表覆盖。"""
    import re

    # 收集「按文档顺序」的引用事件：域内（Zotero 域显示值）+ 域外纯文本
    events = []  # (order_idx, para, nums, source)
    seen_keys = set()
    for f in doc.fields:
        if f.kind == "item" and f.nums:
            key = ("field", f.idx)
            if key not in seen_keys:
                seen_keys.add(key)
                events.append((f.p0, f.idx, f.nums, "field"))
    for pl in doc.plains:
        if pl.ctx == "biblio":
            continue  # 参考文献表自己的 [n] 是条目号，不是引用事件
        events.append((pl.p, 10_000 + pl.p * 1000 + len(events), pl.nums, "plain"))
    events.sort(key=lambda e: (e[0], e[1]))

    first_seen: dict[int, int] = {}   # num → 首现序号（1 起）
    order_seq = 0
    violations = []
    max_seen = 0

    def firsts_of(nums):
        """一组编号里只把「从未见过」的按升序记为首现；返回这组新首现列表。"""
        nonlocal order_seq
        new = []
        for n in sorted(nums):
            if n not in first_seen:
                order_seq += 1
                first_seen[n] = order_seq
                new.append(n)
        return new

    for para, _idx, nums, source in events:
        new_firsts = firsts_of(nums)
        max_seen = max(max_seen, *nums) if nums else max_seen
        for n in new_firsts:
            # 新编号 n 应恰好是第 n 个首现（顺序编码制：首现序==编号值）
            if first_seen[n] != n:
                gap = "跳号" if n > first_seen[n] else "乱序"
                violations.append({
                    "rule": "first_appearance" if gap == "跳号" else "sequence",
                    "num": n, "para": para, "source": source,
                    "detail": f"编号 {n} 是第 {first_seen[n]} 个首现（{gap}）",
                })
        # [3,1] 同组内把已见过的又当新引用—由 first_seen 天然处理

    # 重复首现 = first_seen 里有编号的计数错误（此结构下不可能，改为查引用事件重复报同一新编号）
    # 实际重复首现在顺序编码制表现为「后来才出现的编号小于已有编号」→ sequence 规则已覆盖。

    entries = _bib_entries(doc, mod)
    bib_nums = [e["num"] for e in entries]
    orphan_note = []
    if bib_nums:
        # 文献表应覆盖 1..max_seen；缺项=FAIL，多出=提示
        missing = [n for n in range(1, max_seen + 1) if n not in bib_nums]
        for n in missing:
            violations.append({"rule": "bib_entry_missing", "num": n,
                               "detail": f"正文引了 [{n}]，参考文献表缺第 {n} 条"})
        extra = [n for n in bib_nums if n > max_seen]
        if extra:
            orphan_note.append(f"文献表有 {len(extra)} 条未被正文引用（>={min(extra)}）：提示，不计违例")
        if sorted(bib_nums) != sorted(set(bib_nums)):
            dup = sorted({n for n in bib_nums if bib_nums.count(n) > 1})
            violations.append({"rule": "bib_entry_duplicate", "num": dup,
                               "detail": f"参考文献表编号重复：{dup}"})
    elif max_seen:
        orphan_note.append("未识别到参考文献表条目（需要段落以 [1] 或 1. 开头）：请人工确认")

    return {
        "citation_events": len(events),
        "max_cited": max_seen,
        "bib_entries": len(entries),
        "violation_count": len(violations),
        "violations": violations,
        "notes": orphan_note,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="GB/T 7714 顺序编码制核对（底座=absorbed/zotdocx/analyze.py，MIT）")
    ap.add_argument("input_path", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    mod = _load_analyze()
    if mod is None:
        return EXIT_NO_DEP

    src = args.input_path
    if not src.exists() or not src.is_file() or src.suffix.lower() != ".docx":
        print(f"[not-run] 输入不可用：{src}", file=sys.stderr)
        return EXIT_NOT_RUN
    try:
        from lxml import etree  # noqa: F401  显式探测依赖
        with __import__("zipfile").ZipFile(src) as zf:
            xml = zf.read("word/document.xml")
        doc = mod.Document(xml)
    except Exception as e:
        print(f"[not-run] docx 解析失败：{type(e).__name__}: {e}", file=sys.stderr)
        return EXIT_NOT_RUN

    result = check(doc, mod)
    result["input"] = str(src)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif not args.quiet:
        print(f"input: {src}")
        print(f"citation_events: {result['citation_events']}  max_cited: {result['max_cited']}  bib_entries: {result['bib_entries']}")
        print(f"violations: {result['violation_count']}")
        for v in result["violations"][:40]:
            print(f"- [{v['rule']}] num={v.get('num')} para={v.get('para')} {v['detail']}")
        for n in result["notes"]:
            print(f"note: {n}")
    return EXIT_OK if not result["violation_count"] else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())

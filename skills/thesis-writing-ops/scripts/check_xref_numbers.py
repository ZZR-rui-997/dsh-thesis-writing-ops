# -*- coding: utf-8 -*-
"""check_xref_numbers.py — 图表公式编号交叉引用检查（批次A⑤）

解析底座：absorbed/zotdocx/analyze.py（MIT）——复用其段落遍历与语境分类；
判据（Argus 清单，AGPL 只借判据不借码）：
  1. numbering_gap        编号应连续（图1,图2,图3…不许跳号）
  2. numbering_duplicate  同类编号不得重号（两个「图3」）
  3. reference_dangling   引用了不存在的编号（「见图5」但没有图5）
  4. captioned_not_referenced  有题注却从未被引用（提示级）
  5. reference_before_caption  引用出现在题注之前（前向引用，提示级——
     允许「如图3所示」写在图3前一段的场景极少，默认只提示不强拦；
     实现=首引用段落>题注段落时记 note）
覆盖三类对象：图（图/Figure/Fig.）、表（表/Table/Tab.）、式（式(3-1)/公式(3-1)/(3-1)）。
编号支持两种式样：全篇流水（图1…图9）与章内式（图3-1、式(2-5)）——自动识别。
域内 REF/PAGEREF 交叉引用（Word 域）按其显示值处理；域内文字不重复计。
退出码契约：0=通过 1=FAIL（rule 1-3） 2=输入不可用 3=缺依赖。rule 4/5 是 note 不计 FAIL。
只读。--json 机器可读。

用法：python check_xref_numbers.py <file.docx> [--json] [--quiet]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYZE_PATH = HERE / "absorbed" / "zotdocx" / "analyze.py"

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3

# 题注：段首 图\d / 表\d / Figure \d / Table \d / 式(\d(-\d)?) / 公式(\d...)
CAPTION_RE = {
    "fig": re.compile(r"^\s*(图|Figure|Fig\.?)\s*(\d+(?:-\d+)?)", re.I),
    "tab": re.compile(r"^\s*(表|Table|Tab\.?)\s*(\d+(?:-\d+)?)", re.I),
    "eq":  re.compile(r"^\s*[（(]\s*(\d+(?:-\d+)?)\s*[）)]\s*$|^\s*(?:式|公式)\s*[（(]\s*(\d+(?:-\d+)?)\s*[）)]\s*$"),
    # 例外（2026-12-03 真稿踩坑）：「式（2-1）中：fk、gk 分别为…」是公式符号说明行，
    # 论文标准体例紧跟公式编号行之后；若按题注计会误报重号。判定法：编号后还有
    # 实质性文字（「中：」「中，」「中」「里」等引导语）→ 不是题注。
}
# 式符号说明行判定（与 CAPTION_RE["eq"] 配对使用）：命中 → 该行按普通引用计，不当题注
EQ_EXPLAIN_RE = re.compile(
    r"^\s*(?:式|公式)?\s*[（(]\s*\d+(?:-\d+)?\s*[）)]\s*(?:中|里|为|表示|[：，,；])")
# 引用：见…图3 / 如图3 / 图3所示 / 图3（正文里同段再提）——非段首的图\d 记为引用
REF_RE = {
    "fig": re.compile(r"(图|Figure|Fig\.?)\s*(\d+(?:-\d+)?)", re.I),
    "tab": re.compile(r"(表|Table|Tab\.?)\s*(\d+(?:-\d+)?)", re.I),
    "eq":  re.compile(r"(?:式|公式)\s*[（(]\s*(\d+(?:-\d+)?)\s*[）)]"),
}
# 排除引用误报：图表目录/清单段落
LOF_RE = re.compile(r"^\s*(图|表|插图|表格)(清单|目录|索引)\s*$", re.I)
CHAPTER_NUM_RE = re.compile(r"^\d+-\d+$")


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


def _num_key(kind: str, raw: str):
    """编号 → (kind, is_chaptered, chapter, seq, key)。全篇流水与章内式分开排序。"""
    if "-" in raw:
        ch, seq = raw.split("-", 1)
        return (kind, True, int(ch), int(seq), raw)
    return (kind, False, 0, int(raw), raw)


def scan(doc) -> dict:
    captions: dict[str, list] = {"fig": [], "tab": [], "eq": []}
    refs: dict[str, list] = {"fig": [], "tab": [], "eq": []}

    for i, (txt, ctx) in enumerate(zip(doc.para_text, doc.para_ctx)):
        if ctx == "biblio":
            continue
        if LOF_RE.match(txt):
            continue  # 图表清单页整段跳过
        # 公式编号还常出现在段落末尾独立行（右对齐 (3-1)）——题注正则已含裸 (3-1) 形式
        is_caption_line = False
        for kind, cre in CAPTION_RE.items():
            m = cre.match(txt)
            if m:
                # 公式符号说明行（「式（2-1）中：…」）不是题注，落到下方按引用计
                if kind == "eq" and EQ_EXPLAIN_RE.match(txt):
                    break
                raw = m.group(2) if kind != "eq" else (m.group(1) or m.group(2))
                if raw:
                    captions[kind].append({"num": raw, "para": i, "text": txt[:60]})
                    is_caption_line = True
                    break
        if is_caption_line:
            continue
        for kind, rre in REF_RE.items():
            for m in rre.finditer(txt):
                raw = m.group(m.lastindex) if m.lastindex else None
                if raw:
                    refs[kind].append({"num": raw, "para": i, "text": txt[:60]})

    # 引用位置 vs 题注位置：同段既当题注又当引用已由 is_caption_line 分开
    violations, notes = [], []

    for kind, cn in (("fig", "图"), ("tab", "表"), ("eq", "式")):
        caps = captions[kind]
        rfs = refs[kind]
        # 重号
        seen, dup = {}, []
        for c in caps:
            if c["num"] in seen:
                dup.append(c["num"])
            seen[c["num"]] = c["para"]
        if dup:
            violations.append({"rule": "numbering_duplicate", "kind": cn,
                               "detail": f"重号：{sorted(set(dup))}",
                               "paras": [seen[n] for n in sorted(set(dup))]})
        # 跳号：同类内按 (章,序) 排序后应连续
        if caps:
            keys = sorted({_num_key(kind, c["num"]) for c in caps})
            prev = None
            for k in keys:
                if prev is not None and k[1] == prev[1] and k[2] == prev[2]:
                    if k[3] != prev[3] + 1:
                        violations.append({
                            "rule": "numbering_gap", "kind": cn,
                            "detail": f"{cn}{k[4]} 与 {cn}{prev[4]} 之间跳号",
                        })
                prev = k
        # 悬空引用
        cap_set = {c["num"] for c in caps}
        for r in rfs:
            if r["num"] not in cap_set:
                violations.append({"rule": "reference_dangling", "kind": cn,
                                   "num": r["num"], "para": r["para"],
                                   "detail": f"引用了 {cn}{r['num']} 但没有该题注"})
        # 有题注从未被引用（提示）
        ref_set = {r["num"] for r in rfs}
        for c in caps:
            if c["num"] not in ref_set:
                notes.append(f"{cn}{c['num']}（para {c['para']}）有题注但正文从未引用")
        # 前向引用（提示，rule 5）：首引用段落 > 题注段落
        cap_para = {c["num"]: c["para"] for c in caps}
        first_ref: dict[str, int] = {}
        for r in rfs:
            if r["num"] in cap_para and (r["num"] not in first_ref
                                          or r["para"] < first_ref[r["num"]]):
                first_ref[r["num"]] = r["para"]
        for num, fp in first_ref.items():
            if fp > cap_para[num]:
                notes.append(f"{cn}{num} 首引用在题注之后（para {fp} > {cap_para[num]}）——"
                             "若题注即首次出现属正常（图表随文），仅提示")

    return {"captions": {k: len(v) for k, v in captions.items()},
            "references": {k: len(v) for k, v in refs.items()},
            "violation_count": len(violations),
            "violations": violations,
            "notes": notes}


def main() -> int:
    ap = argparse.ArgumentParser(description="图表公式编号交叉引用检查（底座=absorbed/zotdocx/analyze.py，MIT；判据=Argus 清单）")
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
        with zipfile.ZipFile(src) as zf:
            xml = zf.read("word/document.xml")
        doc = mod.Document(xml)
    except Exception as e:
        print(f"[not-run] docx 解析失败：{type(e).__name__}: {e}", file=sys.stderr)
        return EXIT_NOT_RUN

    result = scan(doc)
    result["input"] = str(src)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif not args.quiet:
        print(f"input: {src}")
        print(f"captions: {result['captions']}  references: {result['references']}")
        print(f"violations: {result['violation_count']}")
        for v in result["violations"][:40]:
            print(f"- [{v['rule']}] {v.get('kind','')} {v.get('num','')} para={v.get('para')} {v['detail']}")
        for n in result["notes"]:
            print(f"note: {n}")
    return EXIT_OK if not result["violation_count"] else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())

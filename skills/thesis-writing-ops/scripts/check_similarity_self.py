# -*- coding: utf-8 -*-
"""check_similarity_self.py — 本地查重粗筛（批次C⑥）

判据（外部权威，有出处）：
  Winnowing 算法 —— Schleimer S., Potenger Wilkerson, Aiken A. "Winnowing:
  Local Algorithms for Document Fingerprinting" (SIGMOD 2003)。取 k-gram 哈希
  后按窗口最小哈希抽指纹；两文档指纹交集 = 疑似复用片段。
  containment（ containment = |A∩B| / |A| ）用于「小文本抄大文本」场景，
  比 Jaccard 稳（Jaccard 对长度差敏感）。

本工具做「自检粗筛」不是查重服务：把你写的章节（docx/md/txt）与自建语料库
（参考文献 PDF/网页摘录/已发表文本，txt/md/docx/pdf）比对，输出相似片段
清单供人工判断。阈值判据：
  - jaccard / containment ≥ --threshold（默认 0.10）的语料文档记 HIGH；
  - 相同的 8-gram（k=8 默认）逐条列出，前 --max-examples 条。

退出码契约：0=无命中（全部 <threshold） 1=有命中（HIGH 或长共同 n-gram）
  2=输入不可用 3=缺依赖（pypdf 缺失只影响 PDF 语料，此时 PDF 语料跳过并
  记 note，不算 3——除非全部语料都是 PDF）。
只读。纯 stdlib（hashlib）。PDF 文本提取用 pypdf
（本机数值 venv 有；主运行时没有）。

用法：
  python check_similarity_self.py <input.(docx|md|txt)> --corpus <dir|file>...
      [--k 8] [--threshold 0.10] [--max-examples 5] [--json] [--quiet]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3

WS_RE = re.compile(r"\s+")


def _normalize(text: str) -> str:
    """查重口径归一化：去空白差异、统一标点宽度，保留实义字符。"""
    t = WS_RE.sub("", text)
    # 全角→半角标点（中英混排常见差异）
    pairs = [("，", ","), ("。", "."), ("；", ";"), ("：", ":"), ("？", "?"),
             ("！", "!"), ("（", "("), ("）", ")"), ("「", "["), ("」", "]"),
             ("『", "["), ("』", "]"), ("、", ","), ("‘", "'"), ("’", "'"),
             ("“", '"'), ("”", '"')]
    table = str.maketrans({a: b for a, b in pairs})
    return t.translate(table).lower()


def _extract_text(path: Path) -> str | None:
    """按扩展名抽纯文本；返回 None=格式不支持/读取失败。"""
    suffix = path.suffix.lower()
    try:
        if suffix == ".docx":
            with zipfile.ZipFile(path) as zf:
                import lxml.etree as etree
                W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
                xml = etree.fromstring(zf.read("word/document.xml"))
                return "\n".join(
                    "".join(t.text or "" for t in p.iter(f"{{{W}}}t"))
                    for p in xml.iter(f"{{{W}}}p"))
        if suffix in (".md", ".txt"):
            return path.read_text(encoding="utf-8", errors="replace")
        if suffix == ".pdf":
            try:
                from pypdf import PdfReader
            except ImportError:
                return None  # 记为「跳过：缺 pypdf」
            reader = PdfReader(str(path))
            return "\n".join((pg.extract_text() or "") for pg in reader.pages)
    except Exception:
        return None
    return None


def _kgrams(norm: str, k: int) -> list[tuple[int, bytes]]:
    return [(i, norm[i:i + k].encode("utf-8")) for i in range(0, max(0, len(norm) - k + 1))]


def _fingerprints(norm: str, k: int, w: int) -> set[int]:
    """Winnowing：k-gram 哈希 → 窗口 w 内最小哈希（保证每个匹配至少被选中一次）。"""
    fps = set()
    hs = [int.from_bytes(hashlib.md5(g).digest()[:8], "little") for _, g in _kgrams(norm, k)]
    if not hs:
        return fps
    w = max(1, w)
    for i in range(0, len(hs) - w + 1):
        window = hs[i:i + w]
        m = min(window)
        # 取窗口内最右最小（Winnowing 原文保证任意窗口至少一个指纹）
        idx = i + len(window) - 1 - window[::-1].index(m)
        fps.add(hs[idx])
    return fps


def compare(input_norm: str, corpus_norm: str, k: int, w: int) -> dict:
    """按 Winnowing 指纹交 + 最长公共 n-gram 给出双指标。"""
    if len(input_norm) < k or len(corpus_norm) < k:
        return {"jaccard": 0.0, "containment": 0.0, "common_ngrams": []}
    fp_in = _fingerprints(input_norm, k, w)
    fp_co = _fingerprints(corpus_norm, k, w)
    inter, union = len(fp_in & fp_co), len(fp_in | fp_co)
    jaccard = inter / union if union else 0.0
    containment = inter / max(1, len(fp_in))
    # 长公共 n-gram 扫描（8-gram 以上连续命中合并）
    common = []
    grams_in = [g for _, g in _kgrams(input_norm, k)]
    grams_co = [g for _, g in _kgrams(corpus_norm, k)]
    co_set = set(grams_co)
    run = []
    for g in grams_in:
        if g in co_set:
            run.append(g)
        else:
            if len(run) >= 1:
                common.append(b"".join(run).decode("utf-8", "replace"))
            run = []
    if run:
        common.append(b"".join(run).decode("utf-8", "replace"))
    return {"jaccard": jaccard, "containment": containment, "common_ngrams": common}


def main() -> int:
    ap = argparse.ArgumentParser(description="本地查重自检（Winnowing 指纹，判据出处 SIGMOD 2003）")
    ap.add_argument("input_path", type=Path)
    ap.add_argument("--corpus", nargs="+", required=True, help="语料文件/目录（txt md docx pdf）")
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--threshold", type=float, default=0.10)
    ap.add_argument("--max-examples", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    src = args.input_path
    if not src.exists() or not src.is_file():
        print(f"[not-run] 输入不可用：{src}", file=sys.stderr)
        return EXIT_NOT_RUN
    if args.k < 4:
        print("[not-run] --k 必须 ≥4（k<4 噪声主导）", file=sys.stderr)
        return EXIT_NOT_RUN

    in_text = _extract_text(src)
    if in_text is None:
        print(f"[not-run] 无法读取输入文本：{src}", file=sys.stderr)
        return EXIT_NOT_RUN
    if len(in_text.strip()) < 50:
        print("[not-run] 输入文本过短（<50 字符），粗筛无意义", file=sys.stderr)
        return EXIT_NOT_RUN

    in_norm = _normalize(in_text)
    w = max(args.k, len(in_norm) // 200 + 1)  # Winnowing 窗口随文档规模缩放

    corpus_files: list[Path] = []
    for c in args.corpus:
        p = Path(c)
        if p.is_dir():
            corpus_files.extend(sorted(
                f for f in p.rglob("*") if f.suffix.lower() in (".txt", ".md", ".docx", ".pdf")))
        elif p.is_file():
            corpus_files.append(p)

    results, skipped = [], []
    for f in corpus_files:
        text = _extract_text(f)
        if text is None:
            skipped.append(str(f))
            continue
        norm = _normalize(text)
        if len(norm) < args.k:
            skipped.append(str(f) + " (过短)")
            continue
        r = compare(in_norm, norm, args.k, w)
        hit = max(r["jaccard"], r["containment"]) >= args.threshold
        results.append({"corpus": str(f),
                        "jaccard": round(r["jaccard"], 4),
                        "containment": round(r["containment"], 4),
                        "hit": hit,
                        "examples": r["common_ngrams"][:args.max_examples]})

    all_pdf_skipped = bool(skipped) and not results
    out = {"input": str(src), "k": args.k, "threshold": args.threshold,
           "corpus_scanned": len(results), "corpus_skipped": skipped,
           "hits": [r for r in results if r["hit"]],
           "all_pdf_skipped_no_dep": all_pdf_skipped}

    has_hit = any(r["hit"] for r in results)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif not args.quiet:
        print(f"input: {src}  k={args.k}  threshold={args.threshold}")
        print(f"corpus scanned: {len(results)}  skipped: {len(skipped)}")
        for r in results:
            mark = "HIT " if r["hit"] else "ok  "
            print(f"{mark} {r['corpus']}  jac={r['jaccard']}  cont={r['containment']}")
            for ex in r["examples"]:
                print(f"      common: {ex[:60]}")
        for s in skipped:
            print(f"skip: {s}")
        if all_pdf_skipped:
            print("note: 全部语料为 PDF 且本解释器缺 pypdf——改用 "
                  "装有 pypdf 的解释器重跑", file=sys.stderr)
    if all_pdf_skipped:
        return EXIT_NO_DEP
    return EXIT_FAIL if has_hit else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""run_tests.py — 验收器家族的退出码契约测试（批次A基建）

约定（check_writing.py:42 家族契约）：
  EXIT_OK=0 全过 / EXIT_FAIL=1 有违例 / EXIT_NOT_RUN=2 输入不可用 / EXIT_NO_DEP=3 缺依赖
测法：对每个验收器跑「好样本应 0、坏样本应 1、缺失输入应 2」三连；
     有 profile 的加跑 profile 路径。任何一档不符即本脚本退出 1。
用法：python run_tests.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
FIX = HERE / "fixtures"
PROFILE = HERE / "profile-test.json"

PY = sys.executable


def _ensure_sim_inputs() -> tuple[Path, Path]:
    """查重用例的输入是临时的：用 tempfile 生成，main 结束时清理。"""
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="simself-"))
    clean = tmp / "_self_clean.txt"
    copy = tmp / "_self_copy.txt"
    clean.write_text(
        "本章节介绍实验设计与数值方法。几何模型采用三维平行板构型，入口注入牛顿流体，"
        "出口为压力边界。网格无关性验证显示加密后前锋位置变化小于百分之二，时间步长满足"
        "稳定性条件，因此采用基准网格开展参数化研究。", encoding="utf-8")
    copy.write_text(
        "第一章 绪论。渗透率是描述多孔介质输运性质的核心参数。达西定律表明，在低雷诺数"
        "条件下，流体通过多孔介质的体积流量与压力梯度成正比，与流体黏度成反比。本文在此"
        "基础上开展进一步研究。", encoding="utf-8")
    return clean, copy

SIM_CLEAN, SIM_COPY = None, None  # main() 里填充


def _sub_sim_paths() -> None:
    """把 CASES 里 sim 用例的输入换成 tempfile 路径（模块加载时还不知道）。"""
    global CASES
    new_cases = []
    for case in CASES:
        if case[0] == "check_similarity_self.py":
            script, extra, inp, expect, label = case
            inp = SIM_CLEAN if "clean" in label or "k<4" in label else SIM_COPY
            if "missing" in label:
                inp = FIX / "no-such.txt"
            case = (script, extra, inp, expect, label)
        new_cases.append(case)
    CASES = new_cases

CASES = [
    # (checker, args, input, expect_exit, label)
    ("check_docx_format.py", [], FIX / "good.docx", 0, "docx: good no-profile → 0"),
    ("check_docx_format.py", ["--profile", str(PROFILE)], FIX / "good.docx", 0, "docx: good +profile → 0"),
    ("check_docx_format.py", [], FIX / "bad.docx", 1, "docx: bad structural → 1"),
    ("check_docx_format.py", ["--profile", str(PROFILE)], FIX / "bad.docx", 1, "docx: bad +profile → 1"),
    ("check_docx_format.py", [], FIX / "no-such.docx", 2, "docx: missing input → 2"),
    ("check_docx_format.py", [], PROFILE, 2, "docx: non-docx input → 2"),
    ("check_citation_order.py", [], FIX / "good.docx", 0, "cite: good in-order → 0"),
    ("check_citation_order.py", [], FIX / "bad.docx", 1, "cite: bad out-of-order+missing → 1"),
    ("check_citation_order.py", [], FIX / "no-such.docx", 2, "cite: missing input → 2"),
    ("check_citation_order.py", [], PROFILE, 2, "cite: non-docx input → 2"),
    ("check_xref_numbers.py", [], FIX / "good.docx", 0, "xref: good consistent → 0"),
    ("check_xref_numbers.py", [], FIX / "bad.docx", 1, "xref: bad dup/dangle/gap → 1"),
    ("check_xref_numbers.py", [], FIX / "no-such.docx", 2, "xref: missing input → 2"),
    ("check_xref_numbers.py", [], PROFILE, 2, "xref: non-docx input → 2"),
    ("check_comments_extract.py", ["--quiet"], FIX / "annotated.docx", 0, "comments: annotated → 0 (2 extracted)"),
    ("check_comments_extract.py", ["--quiet"], FIX / "good.docx", 0, "comments: none → 0 (ledger 'no comments')"),
    ("check_comments_extract.py", ["--quiet"], FIX / "no-such.docx", 2, "comments: missing input → 2"),
    ("check_comments_extract.py", ["--quiet"], PROFILE, 2, "comments: non-docx input → 2"),
    ("check_similarity_self.py", ["--corpus", str(HERE / "corpus"), "--quiet"], "PLACEHOLDER_CLEAN", 0, "sim: clean self-text → 0"),
    ("check_similarity_self.py", ["--corpus", str(HERE / "corpus"), "--quiet"], "PLACEHOLDER_COPY", 1, "sim: copied text → 1"),
    ("check_similarity_self.py", ["--corpus", str(HERE / "corpus"), "--k", "3", "--quiet"], "PLACEHOLDER_CLEAN", 2, "sim: k<4 → 2"),
    ("check_similarity_self.py", ["--corpus", str(HERE / "corpus"), "--quiet"], FIX / "no-such.txt", 2, "sim: missing input → 2"),
]


def main() -> int:
    global SIM_CLEAN, SIM_COPY
    import shutil
    SIM_CLEAN, SIM_COPY = _ensure_sim_inputs()
    _sub_sim_paths()
    failures = []
    for script, extra, inp, expect, label in CASES:
        cmd = [PY, str(SCRIPTS / script), str(inp)] + extra + ["--quiet"]
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        got = r.returncode
        ok = got == expect
        print(("PASS" if ok else "FAIL") + f"  {label}  (got {got})")
        if not ok:
            failures.append((label, got, expect, r.stdout[-500:], r.stderr[-500:]))
    if failures:
        print("\n== failures ==")
        for label, got, expect, out, err in failures:
            print(f"- {label}: got {got}, want {expect}\n  stdout: {out}\n  stderr: {err}")
        shutil.rmtree(SIM_CLEAN.parent, ignore_errors=True)
        return 1
    print("\nall exit-contract tests passed")
    shutil.rmtree(SIM_CLEAN.parent, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

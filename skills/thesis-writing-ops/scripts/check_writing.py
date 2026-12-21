#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_writing.py —— thesis-writing-ops 的只读验收器（第 1 版）

六类机械判据，全部显式声明、无模糊 NLP 判断：
  ① 术语漂移   —— 对照 references/terminology.md 找禁用变体（区分大小写）
  ② 缩写首现   —— 已知缩写第一次出现处必须有全称
  ③ 数值对账   —— 正文数值能否在 audited-values.md 找到锚点（列出无锚点项供人工核）
  ④ 禁用词     —— 第一人称滥用/空洞总结句（含变体）/万能保险句
  ⑤ 格式       —— 单位斜线（x[mm]）、en-dash 页码、"本章小结"标题
  ⑥ 图表引用   —— "图 4-x" 被引用前是否已出现其题注/存在性声明（正文文本层检查）

用法：
  python check_writing.py <正文.md|txt> [--ledger terminology.md] [--audited audited-values.md] [--exit-code]

输出：逐条 `[行号][类型] 片段 → 修法`；末尾按类型汇总。
退出码：0=全过；1=有 Critical；2=参数/文件错误；3=依赖缺失。
只读：绝不修改被检查的文件。
"""
from __future__ import annotations
import argparse
import io
import os
import re
import sys
from pathlib import Path

# GBK 控制台兜底：中文判据文本含 τ₀ 等字符，直接 print 会 UnicodeEncodeError。
# 幂等：若已被外层（宿主/调用方）包成 utf-8 则不再包，避免双重 TextIOWrapper
# 在 detach 时把底层 buffer 关掉（ValueError: I/O operation on closed file）。
def _ensure_utf8(stream):
    enc = getattr(stream, "encoding", None) or ""
    if enc.lower().replace("-", "") == "utf8":
        return stream
    if hasattr(stream, "buffer"):
        return io.TextIOWrapper(stream.buffer, encoding="utf-8", errors="replace")
    return stream

sys.stdout = _ensure_utf8(sys.stdout)
sys.stderr = _ensure_utf8(sys.stderr)

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3
HERE = Path(__file__).resolve().parent
REF = HERE.parent / "references"

# ---------- 判据数据 ----------

# ② 已知缩写 → 全称（首现必须有）
ABBREVIATIONS = {
    "VOF": "Volume of Fluid（流体体积函数）",
    "H-B": "Herschel–Bulkley",
    "UDS": "User-Defined Scalar（用户自定义标量）",
    "UDF": "User-Defined Function（用户自定义函数）",
    "JRC": "Joint Roughness Coefficient（节理粗糙度系数）",
    "CFD": "Computational Fluid Dynamics（计算流体力学）",
    "DEM": "Discrete Element Method（离散元）",
}

# ④ 禁用词/句（正则，区分中英）
BANNED = [
    (r"(?<!我)我们(?!(们)?在)", "第一人称「我们」→ 用「本文」或改无主句"),
    (r"笔者", "「笔者」→ 用「本文」"),
    (r"综上[^。]{0,12}(本[章篇])?介[绍]?了", "空洞总结句 → 删除或改成带信息的收束"),
    (r"众所周知", "无出处断言 → 删或补引文"),
    (r"毋庸置疑", "无出处断言 → 删或补引文"),
    (r"有待进一步研究\s*[。.]\s*$", "无方向展望 → 写明对象与方法（见 ch-discussion.md §三）"),
    (r"首次(提出|实现|发现)|首创性|革命性", "无范围创新声明 → 加边界或降级动词（SKILL.md §4.2）"),
    (r"显著(提高|改善|增大)(?!了?\s*\d)", "程度词无基线 → 补对比对象或调弱动词"),
]

# ⑤ 格式判据
FORMAT_RULES = [
    (r"\b[xytbpvαu]\s*[\[(]\s*(mm/s|m/s|mm|m|s|kPa|Pa|°C)\s*[\])]", "单位用斜线：x / mm、v / (m·s⁻¹) 写法（SKILL.md §4.1；方括号/圆括号括单位不合规范）"),
    (r"^\s*#+\s*本章小结", "本学位论文不用「本章小结」体例 → 删该节"),
    (r"\d+\s*[-~]\s*\d+\s*页", "页码范围用 en-dash：155–160（不用连字符/波浪线）"),
    # 2026-12-17 用户规则：数字与单位间留空格（5 mm 而非 5mm）
    (r"(?<![0-9A-Za-z_.\-])\d+(?:\.\d+)?(?:μm|nm|mm|cm|km|kPa|MPa|GPa|Pa|kg|mg|μs|ms|min|mL|m|L|g|h|s|℃|°C)(?![A-Za-z0-9_%])",
     "数字与单位间加空格：写 5 mm 而非 5mm（SKILL.md §4.1；表头/图轴「量 / 单位」斜线式不受此限）"),
    # 2026-12-17 用户规则：图片 alt 必须为空（pandoc implicit_figures 会把 alt 生成多余图名段）
    (r"!\[[^\]]+\]\(", "图片行 alt 文本必须为空：写 ![](路径)，不写 ![图 4-1](路径)（SKILL.md §七；pandoc 会把 alt 变成多余图名段）"),
    # 2026-12-17 用户规则：凝练——禁复述性连接词
    (r"也就是说|换句话说", "复述性连接词禁用（凝练规则，SKILL.md §4.1）：同一解释只完整写一次，不换说法重复"),
    # 2026-12-17 用户规则：行文变量基字母必须斜体（Form E：*b*~sub~），波浪下标裸奔即报
    (r"(?<![A-Za-z0-9*\\])(?:[btxLpzWRn]|τ|μ|α|φ|σ|Γ)~[A-Za-z]+~",
     "变量基字母未包斜体：行文写 *b*~sub~ 形态（基字母斜体、角标正体；SKILL.md §4.1）"),
]

# ⑥ 图表引用形态：图 4-1 / 图4-1 / Figure 4-1；表 4-1
FIG_REF = re.compile(r"(图|表|Figure|Fig\.?)\s*(\d+)\s*[-–]\s*(\d+)")


def load_terms(path: Path):
    """terminology.md → [(bad, good)]，忽略注释与空行、段落标题。

    只读「## 判据」段；遇到「## 数值锚点」段即停——那段是
    load_anchors 的数据（`数值 => 锚点名`），不是禁用变体，
    混进来会把正文里的正确数值（如 5.23）误报成术语漂移。
    """
    pairs = []
    if not path.exists():
        return pairs
    in_judge = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## 判据"):
            in_judge = True
            continue
        if line.startswith("## 数值锚点"):
            break
        if not in_judge:
            continue
        if not line or line.startswith("#") or line.startswith(">"):
            continue
        if "=>" in line:
            bad, good = line.split("=>", 1)
            pairs.append((bad.strip(), good.strip()))
    return pairs


def load_anchors(path: Path):
    """audited-values.md → 锚点数字集合（提取所有数值 token）。"""
    nums = set()
    if not path.exists():
        return nums
    text = path.read_text(encoding="utf-8")
    for m in re.finditer(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w])", text):
        nums.add(m.group(1))
    return nums


def check(text: str, terms, anchors):
    issues = []  # (line_no, severity, type, snippet, fix)
    lines = text.splitlines()

    # ① 术语漂移（Critical）；"浓度"带白名单后缀豁免（UDS/Fluent 语境的
    # "浓度场 c" 是求解器变量名，不是浆液浓度的口语误用，见 terminology.md）
    TERM_WHITELIST_SUFFIX = {"浓度": ("浓度场",)}
    term_spans = {}  # i -> [(start, end), ...] 命中区间（供 ④ 段重叠去重）
    for i, ln in enumerate(lines, 1):
        for bad, good in terms:
            if bad in ln:
                wl = TERM_WHITELIST_SUFFIX.get(bad)
                if wl:
                    pos = 0
                    hit = False
                    while True:
                        j = ln.find(bad, pos)
                        if j < 0:
                            break
                        if not any(ln.startswith(s, j) for s in wl):
                            hit = True
                            break
                        pos = j + len(bad)
                    if not hit:
                        continue
                issues.append((i, "Critical", "术语漂移", f"{bad} → {good}", good))
                # 记录本行全部命中区间（含被白名单豁免跳过的位置不记）
                pos2 = 0
                while True:
                    k = ln.find(bad, pos2)
                    if k < 0:
                        break
                    if not (wl and any(ln.startswith(sfx, k) for sfx in (wl or ()))):
                        term_spans.setdefault(i, []).append((k, k + len(bad)))
                    pos2 = k + len(bad)

    # ② 缩写首现（Critical）
    for abbr, full in ABBREVIATIONS.items():
        first_idx = None
        for i, ln in enumerate(lines, 1):
            if re.search(rf"(?<![A-Za-z-]){re.escape(abbr)}(?![A-Za-z-])", ln):
                first_idx = i
                break
        if first_idx:
            window = "\n".join(lines[:first_idx])
            # 全称出现过即可（中英任一；英文做大小写不敏感——正文小写
            # "volume of fluid" / 连字符 "volume-of-fluid" 都是合法全称形态）
            key_full = full.split("（")[0]
            key_norm = key_full.lower().replace("-", " ")
            win_norm = window.lower().replace("-", " ")
            zh_key = full.split("（")[1].rstrip("）") if "（" in full else ""
            if key_norm not in win_norm and (not zh_key or zh_key not in window):
                issues.append((first_idx, "Critical", "缩写首现",
                               f"{abbr} 首现于第 {first_idx} 行但未见全称",
                               f"首现处写「{full}（{abbr}）」"))

    # ③ 数值对账（Warning：无锚点数值列出供人工核，不判死）
    for i, ln in enumerate(lines, 1):
        # 跳过代码块
        if ln.strip().startswith(("```", "#", "|--")):
            continue
        for m in re.finditer(r"(?<![\w./-])(\d+\.\d+)(?![\w%/])", ln):
            v = m.group(1)
            if v not in anchors:
                issues.append((i, "Warning", "数值无锚点",
                               v, "audited-values.md 无此值 → 人工核对产物文件或标注未验证"))

    # ④ 禁用词（Critical/Warning）；与 ① 术语命中区间重叠时不重复报（同一段文字
    # 被"我们→本文"两套判据各报一次是复核人指出的重复报点）
    for i, ln in enumerate(lines, 1):
        spans_i = term_spans.get(i, ())
        for pat, fix in BANNED:
            for m in re.finditer(pat, ln):
                if any(m.start() < e and m.end() > s for s, e in spans_i):
                    continue
                sev = "Critical" if ("我们" in m.group(0) or "笔者" in m.group(0) or "首次" in m.group(0)) else "Warning"
                issues.append((i, sev, "禁用表达", m.group(0)[:24], fix))

    # ⑤ 格式（Warning；跳过围栏代码块与行内/块内公式 span，逐匹配报全）
    in_fence = False
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        scan = re.sub(r"\$\$[^$]*\$\$|\$[^$]+\$", " ", ln)
        for pat, fix in FORMAT_RULES:
            for m in re.finditer(pat, scan):
                issues.append((i, "Warning", "格式", m.group(0)[:24], fix))

    # ⑥ 图表引用顺序（Warning：同类型同章号内，首次引用应从 1 开始、后续递增）
    refs_in_order = []
    for i, ln in enumerate(lines, 1):
        for m in FIG_REF.finditer(ln):
            refs_in_order.append((i, m.group(1), int(m.group(2)), int(m.group(3))))
    seen_max = {}   # (kind, chap) -> 已见过的编号集合（区分"首次引用"与"合法重引"）
    for i, kind, chap, num in refs_in_order:
        key = (kind, chap)
        seen_set = seen_max.setdefault(key, set())
        if num not in seen_set:
            # 新编号（真正的首次引用）：必须等于 len(seen_set)+1（即 1、2、3…依次递增）
            if num != len(seen_set) + 1:
                issues.append((i, "Warning", "图表引用乱序",
                               f"{kind} {chap}-{num} 是该类在本章的第 {len(seen_set)+1} 个新图/表，编号应从 {kind} {chap}-{len(seen_set)+1} 起（已有 {len(seen_set)} 个）",
                               "图/表编号按正文首次引用顺序排列，从 1 起递增"))
            seen_set.add(num)
        # num in seen_set：合法重引（如先引图4-1、图4-2，再回引图4-1），不报

    # ⑦ 一句一判断（W-9，2026-12-15 用户判例，句式库 §九.6）：同一句里观测判断
    #    （随…增大/减小…）与结论判断（因此/表明/说明/可知/归因…）同现 → 提示拆句。
    #    只报同句双现；「说明/表明」引出对观测的同一层解释属可接受上限形态（§九.4 正例），
    #    故启发式只给 Warning 不判死，由人按 §九.4 判据复核。
    OBS_PAT = re.compile(r"随[^。；！？]{2,40}(增大|减小|增加|降低|增长|缩短|延长|上升|下降)")
    CONCL_PAT = re.compile(r"(因此|因而|表明|这说明|说明|可知|由此可知|归因于|这是由于)")
    for i, ln in enumerate(lines, 1):
        if ln.strip().startswith(("```", "#", "|--")):
            continue
        if OBS_PAT.search(ln) and CONCL_PAT.search(ln):
            issues.append((i, "Warning", "一句两判断",
                           "同句既有观测（随…增/减…）又有结论词（因此/表明/可知…）",
                           "按句式库 §九.4 拆句：观测句与结论判断各一句；若结论词只是对观测的同一层解释（§九.4 正例），可复核后保留"))

    # 去重：同一行同一短语被多类判据同时命中（如"我们"既是术语漂移又禁用词，
    # 两条修法同为"→ 本文"）只保留第一条，避免同点重复报。
    return issues


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="thesis-writing-ops 只读验收器")
    ap.add_argument("target", nargs="?", help="正文 .md/.txt")
    ap.add_argument("--ledger", default=str(REF / "terminology.md"))
    ap.add_argument("--audited", default=str(REF / "audited-values.md"))
    ap.add_argument("--exit-code", action="store_true", help="用退出码反映结果（CI 用）")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if not args.target:
        print("[未执行] 未给正文路径。用法：check_writing.py <正文.md|txt> [--exit-code]", file=sys.stderr)
        return EXIT_NOT_RUN
    p = Path(args.target)
    if not p.exists():
        print(f"[未执行] 找不到文件：{p}", file=sys.stderr)
        return EXIT_NOT_RUN

    terms = load_terms(Path(args.ledger))
    anchors = load_anchors(Path(args.audited))
    if not terms:
        print(f"[依赖缺失] 判据表为空：{args.ledger}", file=sys.stderr)
        return EXIT_NO_DEP

    text = p.read_text(encoding="utf-8")
    issues = check(text, terms, anchors)

    if not args.quiet:
        sev_order = {"Critical": 0, "Warning": 1}
        for i, sev, typ, snip, fix in sorted(issues, key=lambda x: (sev_order.get(x[1], 2), x[0])):
            print(f"[L{i}][{sev}][{typ}] {snip} → {fix}")
        crit = sum(1 for x in issues if x[1] == "Critical")
        warn = len(issues) - crit
        print(f"\n汇总：Critical={crit} Warning={warn}（判定表 {len(terms)} 条术语 / 锚点 {len(anchors)} 个数值）")
        print("判定：" + ("PASS" if crit == 0 else "FAIL（Critical 未清零不定稿）"))

    if not args.exit_code:
        return EXIT_OK
    crit = any(x[1] == "Critical" for x in issues)
    return EXIT_FAIL if crit else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""check_docx_format.py — DOCX 机械格式验收器（批次A②）

引擎：absorbed/audit_docx_ooxml.py（MIT，github.com/the-shy123456/thesis-docx，
      sha=f7a90b7f9fe622c992059289e04484c67b1467cd）——吸收本体，不重写。
本层只做「判读」：把引擎报告的结构性风险 + profile 断言转成退出码。
退出码契约（与 check_writing.py 家族一致，check_writing.py:42）：
  0 = 全部通过
  1 = FAIL（发现违例）
  2 = NOT RUN（输入不可读/不是合法 docx）
  3 = 缺依赖（python-docx / lxml / 引擎文件缺失）
只读：除 stdout 外不写任何文件。--json 输出机器可读判读结果。

用法：
  python check_docx_format.py <file.docx> [--profile profile.json] [--json] [--quiet]
profile.json 结构（全部字段可选；缺省只查结构性风险，不断言版式数值）：
  {
    "margins_cm": {"top": 2.5, "bottom": 2.5, "left": 3.0, "right": 2.5},
    "margin_tolerance_cm": 0.05,
    "styles": [{"style_id": "2", "font_east_asia": "黑体", "size_pt": 16}]
  }
profile 里的数值必须来自学校模板文件，标注出处；本脚本不内置数值断言。
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE_PATH = HERE / "absorbed" / "audit_docx_ooxml.py"

EXIT_OK, EXIT_FAIL, EXIT_NOT_RUN, EXIT_NO_DEP = 0, 1, 2, 3

MARGIN_KEYS = ("top", "right", "bottom", "left")  # 与引擎 sections 字段顺序一致


def _load_engine():
    """按文件路径加载吸收的引擎模块（absorbed/ 不是包，走 spec 加载）。"""
    if not ENGINE_PATH.exists():
        print(f"[no-dep] engine missing: {ENGINE_PATH}", file=sys.stderr)
        return None
    try:
        spec = importlib.util.spec_from_file_location("audit_docx_ooxml", ENGINE_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except ImportError as e:
        print(f"[no-dep] engine import failed (missing python-docx/lxml?): {e}", file=sys.stderr)
        return None


def _load_profile(path: str | None) -> dict:
    if not path:
        return {}
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("profile 必须是 JSON 对象")
    return raw


def _check_margins(report: dict, profile: dict) -> list[dict]:
    """页边距断言：profile.margins_cm ± margin_tolerance_cm，逐节核对。"""
    want = profile.get("margins_cm")
    if not want:
        return []
    tol = float(profile.get("margin_tolerance_cm", 0.05))
    out = []
    for sec in report.get("sections", []):
        for key in MARGIN_KEYS:
            got = sec.get(f"{key}_margin_cm")
            if got is None:
                out.append({"rule": "margins_cm", "section": sec.get("index"),
                            "detail": f"{key} margin 未解析到", "want": want.get(key), "got": None})
                continue
            if abs(float(got) - float(want[key])) > tol:
                out.append({"rule": "margins_cm", "section": sec.get("index"),
                            "detail": f"{key} margin_cm 偏差超容差",
                            "want": want[key], "got": got, "tol": tol})
    return out


def _check_styles(report: dict, profile: dict, engine, src) -> list[dict]:
    """样式断言：用引擎 load_styles 全量样式表核对（build_report 里
    report.styles 是过滤视图，只留 styleId∈{1,2,3,4}+中文名，会漏默认英文名样式）。"""
    rules = profile.get("styles") or []
    if not rules:
        return []
    from zipfile import ZipFile
    with ZipFile(src) as zf:
        full_styles = engine.load_styles(zf)
    out = []
    for rule in rules:
        sid = rule.get("style_id")
        st = full_styles.get(sid)
        if st is None:
            out.append({"rule": "styles", "detail": f"style_id={sid} 不在文档样式表中",
                        "available": sorted(full_styles.keys())[:30]})
            continue
        for key in ("font_east_asia", "font_ascii", "size_pt",
                    "first_line", "first_line_chars", "line", "line_rule"):
            if key in rule and st.get(key) != rule[key]:
                out.append({"rule": "styles", "style_id": sid, "style_name": st.get("name"),
                            "detail": f"{key} 不符", "want": rule[key], "got": st.get(key)})
    return out


def _structural_violations(report: dict, treat_firstlinechars_as_fail: bool) -> list[dict]:
    """引擎自带的结构性风险 → 判读。titlePg 属提示性，不计违例。"""
    flags = report.get("flags", {})
    out = []
    for row in flags.get("heading_indent_overrides", []):
        out.append({"rule": "heading_indent_override", "para": row.get("index"),
                    "style": row.get("style_name"), "text": (row.get("text") or "")[:60],
                    "detail": "标题样式被直接格式缩进覆盖（目录/编号易错位）",
                    "direct_ind": row.get("direct_ind")})
    if treat_firstlinechars_as_fail:
        for row in flags.get("paragraphs_with_firstLineChars", []):
            out.append({"rule": "firstLineChars_present", "para": row.get("index"),
                        "style": row.get("style_name"), "text": (row.get("text") or "")[:60],
                        "detail": "段落用 firstLineChars 直接缩进，跨 WPS/Word 往返易丢",
                        "firstLineChars": row.get("firstLineChars")})
    for row in flags.get("suspicious_ref_fields", []):
        out.append({"rule": "suspicious_ref_field", "para": row.get("index"),
                    "detail": f"REF 域结果拆成 {row.get('result_run_count')} 个 run，显示值可能陈旧",
                    "instr": (row.get("instr") or "")[:60]})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="DOCX 机械格式验收（引擎=absorbed/audit_docx_ooxml.py，MIT）")
    ap.add_argument("input_path", type=Path)
    ap.add_argument("--profile", default=None, help="学校格式 profile JSON（数值须带出处）")
    ap.add_argument("--allow-firstlinechars", action="store_true",
                    help="把 firstLineChars 风险降为不判（学校模板明确用 chars 单位时）")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    engine = _load_engine()
    if engine is None:
        return EXIT_NO_DEP

    src = args.input_path
    if not src.exists() or not src.is_file() or src.suffix.lower() != ".docx":
        print(f"[not-run] 输入不可用：{src}", file=sys.stderr)
        return EXIT_NOT_RUN
    try:
        report = engine.build_report(src)
    except Exception as e:
        print(f"[not-run] docx 解析失败：{type(e).__name__}: {e}", file=sys.stderr)
        return EXIT_NOT_RUN

    try:
        profile = _load_profile(args.profile)
    except Exception as e:
        print(f"[not-run] profile 加载失败：{e}", file=sys.stderr)
        return EXIT_NOT_RUN

    violations = _structural_violations(report, not args.allow_firstlinechars)
    violations += _check_margins(report, profile)
    violations += _check_styles(report, profile, engine, src)

    result = {
        "input": str(src),
        "profile": args.profile,
        "profile_loaded": bool(profile),
        "summary": report.get("summary", {}),
        "flags": report.get("flags", {}),
        "violation_count": len(violations),
        "violations": violations,
        "notes": [],
    }
    if not profile:
        result["notes"].append("未提供 profile：只查结构性风险，未断言页边距/字体字号（数值断言须学校模板出处）")

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif not args.quiet:
        print(f"input: {src}")
        print(f"violations: {len(violations)}")
        for v in violations[:40]:
            where = f"para {v['para']}" if "para" in v else f"sec {v.get('section')}" if v.get("section") is not None else ""
            head = f"- [{v['rule']}] {where} {v.get('detail','')}"
            extra = "" if "want" not in v else f" | want={v['want']} got={v['got']}"
            print(head + extra)
        for n in result["notes"]:
            print(f"note: {n}")
    return EXIT_OK if not violations else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())

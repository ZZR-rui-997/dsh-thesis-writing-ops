# 吸收资产登记簿（absorbed-registry）

> 本目录收录按「吸收=搬可执行资产本体」硬约束（用户 2026-12-03）从外部项目吸收的代码。
> 规矩：许可证允许才入库；文件头保留声明；来源/版本/许可/改动清单逐条登记；未经本登记簿记录的吸收视为违规。

## 1. audit_docx_ooxml.py

- 来源：https://github.com/the-shy123456/thesis-docx/blob/main/scripts/audit_docx_ooxml.py
- 抓取方式：GitHub Contents API（raw.githubusercontent 在本环境不稳定，最终经 raw 落盘），sha=f7a90b7f9fe622c992059289e04484c67b1467cd，size=17575 字节
- 许可证：MIT（LICENSE 全文随附于 LICENSE-thesis-docx.txt，"Copyright (c) 2026"）
- 吸收日期：2026-12-03
- 功能：DOCX/OOXML 论文审计——styles.xml 逐样式（w:ind firstLine/firstLineChars/left/right、w:spacing、rFonts ascii/eastAsia、w:sz 半点→磅）、numbering.xml pStyle 挂接、每个 w:sectPr（titlePg/pgSz/pgMar/pgNumType/header·footerReference 经 _rels 解析）、段落级 styleId+直接格式缩进覆盖+REF 域陈旧显示值扫描（suspicious_ref_fields）、标题缩进覆盖 flag（HEADING_STYLE_IDS={2,3,4}）；输出 JSON+TXT
- 验证状态：**已验收（2026-12-03，批次A②）**——check_docx_format.py 判读层调用其 load_styles/load_numbering/load_sections/build_flags/build_report，tests/run_tests.py 6 用例（good→0/bad→1/缺失→2×2）全过；profile 断言改用 load_styles 全量表（build_report.styles 是过滤视图的坑已记录）
- 本地改动：未改引擎本体一字；适配在判读层 check_docx_format.py（引擎 importlib 加载 + EXIT 0/1/2/3 包装）

## 2. zotdocx/（解析层子集）

- 来源：https://github.com/HbS66-pro/zotdocx（MIT，LICENSE 全文随附于 LICENSE-zotdocx.txt，"Copyright (c) 2026 zotdocx contributors"）
- 吸收日期：2026-12-03；抓取方式：GitHub Contents API base64（raw.githubusercontent 在本环境大面积连接重置，不可依赖）
- 入库文件与原始大小：
  - `zotdocx/analyze.py`（8987B，=原 zotdocx/analyze.py）：双轨解析——fldChar 栈配对分域内/域外、ZOTERO_ITEM/ZOTERO_BIBL 识别、CSL_CITATION JSON 提取、NUM_RE 全角标点方括号编号、CAP_RE/NOTE_RE/BIBLIO_HEAD_RE 段落分类（body/table/caption/note/biblio）、上标判定
  - `zotdocx/docxfile.py`（2025B，=原 zotdocx/docxfile.py）：zip 成员读写（只改 word/document.xml 其余逐字节拷贝的底座）
  - `zotdocx/make_fixture.py`（5293B，=原 tests/make_fixture.py）：构造测试 fixture 的生成器
  - `zotdocx/audit.py`（3412B，=原 tests/audit.py）：审计用法示例
- 验证状态：**已验收（2026-12-03，批次A④⑤）**——analyze.py 实跑：para_text/para_ctx 分类正确（body/biblio）、plains 双轨提取正确（域内 fldChar 与域外 NUM_RE）；check_citation_order.py 与 check_xref_numbers.py 均以它为底座，tests/run_tests.py 8 用例全过
- 未吸收（暂不需要）：cli.py/lift.py/renumber.py/patch.py/heal.py/repair.py/library.py/demo.py 及 tests 其余——写侧功能，缺口④⑤只需读侧解析层；需要重排功能时再按同一流程补登记
- 本地改动：未改 analyze.py 本体一字；两个判读器（④⑤）importlib 加载它并各自实现判读（④首现顺序判据 first_seen[n]!=n；⑤Argus 五规则）

## 3. LICENSE-thesis-docx.txt / LICENSE-zotdocx.txt

- 各自项目的 MIT 许可证原文快照（1056B / 1077B）

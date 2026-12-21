# -*- coding: utf-8 -*-
"""make_docx_fixtures.py — 构造验收器测试用的好/坏 docx 样本（批次A验收基建）

好样本 good.docx 满足：标题样式无直接缩进覆盖、无 firstLineChars 段落、
页边距 2.5/3.0/2.5 cm（上下左右）、正文宋体小四（12pt）。
坏样本 bad.docx 故意埋四类违例，供验收器「能 fail」验证：
  1. 标题样式带直接缩进覆盖（heading_indent_override）
  2. 段落 firstLineChars=200（firstLineChars_present）
  3. 页边距右 2.0cm（profile margins_cm 断言应触发）
  4. 标题字号 10.5pt（profile styles 断言应触发）
用法：python make_docx_fixtures.py <out_dir>
（生成后跑 fixture 的命令见 FIXTURE_PLAN 注释块底部；两样本生成即验证，不写其它文件）
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Cm, Pt

from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = lambda tag: "{%s}%s" % (W_NS, tag)


def _base_doc(title_text: str) -> Document:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(W("eastAsia"), "宋体")
    # 标题样式：黑体三号（16pt），无缩进
    for sid, name in (("2", "heading 2"),):
        hs = doc.styles[name]
        hs.font.name = "SimHei"
        hs.font.size = Pt(16)
        hrpr = hs.element.get_or_add_rPr()
        hrpr.get_or_add_rFonts().set(W("eastAsia"), "黑体")
    return doc


def _set_page_margins(doc: Document, top, bottom, left, right):
    for sec in doc.sections:
        sec.top_margin = Cm(top)
        sec.bottom_margin = Cm(bottom)
        sec.left_margin = Cm(left)
        sec.right_margin = Cm(right)


def _add_para(doc: Document, text: str, style=None,
              firstlinechars=None, heading_direct_indent=None):
    p = doc.add_paragraph(text, style=style)
    ppr = p._p.get_or_add_pPr()
    if firstlinechars is not None:
        ind = ppr.find(W("ind"))
        if ind is None:
            ind = etree.SubElement(ppr, W("ind"))
        ind.set(W("firstLineChars"), str(firstlinechars))
    if heading_direct_indent is not None:
        ind = ppr.find(W("ind"))
        if ind is None:
            ind = etree.SubElement(ppr, W("ind"))
        ind.set(W("firstLine"), str(heading_direct_indent))
    return p


def make_good(out: Path):
    doc = _base_doc("好样本")
    _set_page_margins(doc, 2.5, 2.5, 3.0, 2.5)
    doc.add_paragraph("第一章 绪论", style="heading 2")
    for _ in range(3):
        _add_para(doc, "这是正文段落，首行由样式统一管理，没有直接缩进覆盖。")
    _add_para(doc, "顺序编码制引注[1]与[2,3]按首现顺序出现，见文献[1-3]汇总。")
    _add_para(doc, "实验装置如图1所示，测得结果见表1与表2；据式(3-1)计算渗透率。")
    _add_para(doc, "对照组数据见表2，对照曲线见图2。")
    doc.add_paragraph("图1 实验装置示意图")
    doc.add_paragraph("图2 对照组曲线")
    doc.add_paragraph("表1 测量结果")
    doc.add_paragraph("表2 对照组数据")
    doc.add_paragraph("(3-1)")
    _add_para(doc, "式(3-1)中：K 为渗透率；Q 为流量；μ 为黏度。")   # 符号说明行≠题注（2026-12-03 真稿坑）
    _add_para(doc, "将式(3-1)代入上式可得解析解。")
    doc.add_paragraph("参考文献")
    doc.add_paragraph("[1] 张三. 某研究[J]. 某学报, 2024, 1(2): 1-10.")
    doc.add_paragraph("[2] 李四. 另一研究[J]. 另一学报, 2023, 2(1): 5-15.")
    doc.add_paragraph("[3] 王五. 第三研究[J]. 第三学报, 2022, 3(3): 20-30.")
    doc.save(str(out))


def make_bad(out: Path):
    doc = _base_doc("坏样本")
    _set_page_margins(doc, 2.5, 2.5, 3.0, 2.0)   # 违例3：右边距 2.0
    _add_para(doc, "第一章 绪论", style="heading 2",
              heading_direct_indent=420)          # 违例1：标题带直接缩进
    _add_para(doc, "违例2：段落用 firstLineChars 缩进。", firstlinechars=200)
    _add_para(doc, "违例5：先引[3]后引[1]，乱序。见文献[3]与[1]。")
    _add_para(doc, "违例6：引用了不存在的图5，见图5；且重号图2出现两次题注。")
    doc.add_paragraph("图1 实验装置示意图")
    doc.add_paragraph("图2 对照组曲线")
    doc.add_paragraph("图2 对照组曲线（重复题注）")
    doc.add_paragraph("表1 测量结果")
    doc.add_paragraph("表3 缺表2直接跳到表3")
    doc.add_paragraph("(3-1)")
    doc.add_paragraph("(3-1)")   # 违例7：式编号重号（裸编号行两行相同）
    doc.add_paragraph("参考文献")
    doc.add_paragraph("[1] 张三. 某研究[J]. 某学报, 2024, 1(2): 1-10.")
    doc.add_paragraph("[2] 李四. 另一研究[J]. 另一学报, 2023, 2(1): 5-15.")
    # 违例4：标题样式字号改成 10.5pt（直接改样式定义）
    hs = doc.styles["heading 2"]
    hs.font.size = Pt(10.5)
    doc.save(str(out))


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)
    make_good(out_dir / "good.docx")
    make_bad(out_dir / "bad.docx")
    print(f"fixtures written: {out_dir/'good.docx'}, {out_dir/'bad.docx'}")

# 学校格式 checklist 怎么用（批次C⑦ 口径文件）

> 定位：不是新工具，是把「学校格式 checklist 固化」落到 ②号工具
> check_docx_format.py 的 **profile 机制**上——2026-12-03 评估结论：
> 学校 checklist 的可机械校验部分（页边距/字号/字体/样式）与 ② 的
> profile 断言是同一件事，不新建第七个工具，避免同一坑两套判据。

## 一、什么进 profile（可机械校验 → 必进）

学校《学位论文格式规范》里凡是「一个数值 + 一个对象」的条款：

| checklist 条款 | profile 字段 | 出处要求 |
|---|---|---|
| 页边距（上下左右） | `margins_cm` + `margin_tolerance_cm` | 学校规范页码 |
| 章标题字号/中文字体 | `styles[].size_pt` / `font_east_asia` | 学校规范页码 |
| 正文样式 | `styles[]`（style_id 用文档实际 styleId） | 同上 |
| 行距（后续版本可加） | 规划中：`line_spacing` | — |

**每条数值必须在 profile 的 `_sources` 里标注出处**（学校文件名+页码）；
无出处的数值不许进 profile（底线②：基准本身也要核）。

## 二、什么不进 profile（机械校验不了的）

- 「图表要有编号」「参考文献著录格式符合 GB/T 7714」→ 已由
  check_xref_numbers.py / check_citation_order.py 承接，不重复。
- 「论文结构完整」「页眉按学校要求」这类需要人判断的 → 留在人工
  checklist，本 skill 的 L2 盲审环节兜底。

## 三、固化流程（拿到学校文件后 30 分钟内可完成）

1. 通读学校《格式规范》，把可机械校验条款抄成 profile JSON
   （模板见 `tests/profile-test.json` 的结构，数值换成学校真值）。
2. 每条数值标出处；拿不准的条款进「人工 checklist」不进 profile。
3. 用学校模板 docx 跑一遍 `check_docx_format.py --profile 学校.json`
   ——**模板本身必须 EXIT 0**（模板即基准；跑不过=profile 抄错，
   不是模板错，先查 profile）。
4. profile 存到论文项目里（不进 skill 目录——学校相关，各项目自管），
   skill 目录只留本口径文件与测试 profile。

## 四、与三层验收的关系

- L1 自检：`check_docx_format.py --profile` + ④⑤⑥ 三件套。
- L2 盲审：盲审人只看内容与口径，机械格式已由 profile 保证——盲审
  发现格式问题=profile 有缺口，回填 profile 而不是改文档。
- profile 是「学校标准的机器可读形态」，改动 profile 必须附学校文件
  出处 diff。

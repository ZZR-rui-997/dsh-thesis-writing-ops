# 审稿回复 / 模拟审稿 / 统计审查 / 数据声明（薄指路 + 本课题注意事项）

> 这四件事都有专精 skill（WorkBuddy 版，未链入 DSH）。本文件只写**何时用、
> 去哪读、本课题的特殊注意**——不重实现，重实现只会得到劣化副本。

## 一、审稿意见回复（nature-response）

- **何时**：收到审稿意见/盲审意见要逐条回复；导师转发意见让改。
- **去哪读**：`~/workbuddy/skills/nature-response/SKILL.md`
  （intake-and-routing / comment-taxonomy / action-mapping / difficult-cases）。
- **本课题注意**：
  - 中文盲审意见按"必须改 / 建议改 / 误读"三类先分拣再动手（comment-taxonomy
    的中文应用）；误读类先礼貌澄清，不直接改文。
  - 每条回复 = 逐条引用意见 + 改动位置（章节/页/行）+ 改动内容 diff + 为什么这样改。
  - 改动要真落到 docx 后再声明"已改"——回复信里不许出现还没落盘的改动。
  - "高水压"类口径质疑按 SKILL.md §二已否决清单的表述回复（两种口径 + 承认
    需流固耦合的第三口径），不要临场发明新说法。
- **四类意见 → 四种动作（v2026-12-12，吸收自 claude-scholar review-response，
  L3 原文抽验全过；与上面 nature-response 三分拣互补——那份管分拣，这份管动作）**：
  - Major concern（方法/结论级质疑）→ **Accept + 补实验或补论证**：给出新增
    分析/实验及其落盘位置；答不动的转 Defend，不许空口。
  - Minor concern（局部修改）→ **Clarify + 定点改**：指明章节/页/行的前后对照。
  - Typo/presentation → **批量清单**：一表列全，标"已全部改正"。
  - Misunderstanding（误读）→ **Defend with anchor**：先复述对方理解，再指出
    原文何处已说明（页/行/公式号），语气感谢不辩解。
  - **证据锚点行规则（每条回复必须含其一）**：论文位置 / 结果表·图·分析产物 /
    引文或证据记录 ID / 已排期实验及其状态 / `unresolved`（无证据时明写，不许
    假装解决）。禁止出现"我们补了实验""结果表明"而不点名具体产物的句子。

## 二、模拟审稿（nature-reviewer）

- **何时**：章节定稿前自查；投稿/送审前预演。
- **去哪读**：`~/workbuddy/skills/nature-reviewer/SKILL.md`
  （review-axes / qa-checklist / forensic-consistency-audit / report-structure）。
- **本课题注意**：重点审三条——①结论是否超出证据（多维交叉是否真的 ≥3 独立
  角度）；②"高水压"表述是否越界；③每个数字能否回溯 audited-values.md。
  审出的问题按 Critical/Warning/Info 分级，Critical 必须改完才算定稿。

## 三、统计报告审查（nature-statistics）

- **何时**：结果/摘要里出现统计量（均值±范围、变异系数、拟合优度）时。
- **去哪读**：`~/workbuddy/skills/nature-statistics/SKILL.md`
  （statistical-reporting / common-failure-modes / reviewer-checklist）。
- **本课题注意**：本课题统计简单（20 次实现的均值±标准差、变异系数、H 反演），
  常见坑就三条——①报 `1.333 ± 0.006` 必须注明 n=20 与是标准差还是半宽；
  ②变异系数 0.34% 这种精度要与量测精度匹配，不许虚报位数；③"理论 1.331"
  这类对照值必须给公式或文献出处。

## 四、数据与代码可用性声明（nature-data）

- **何时**：学位论文"附表/附录"声明、期刊投稿 Data Availability。
- **去哪读**：`~/workbuddy/skills/nature-data/SKILL.md`
  （repository-and-identifiers / fair-metadata-checklist）。
- **写作项目注意**：数据在哪（数值产物目录 + 项目内部台账 out/sim/）、
  代码三处同步（SKILL.md §八）、生成库 FracGen 的引用方式（Li 等作者的
  引用格式）；涉密/内部数据如实写"可得自作者"。

## 五、深读论文（nature-paper-card / paper-xray）

- **何时**：精读对标文献（Chen 2026 / Li 2025 / Sha 2025 这类要逐字段用的）。
- **去哪读**：DSH 已装 `nature-paper-card`（含 evidence-and-provenance /
  research-idea-gates）；深挖"作者实际怎么做的"再读
  `nature-paper-xray/references/deep-reading-protocol.md`。
- **本课题注意**：读 Chen 2026 时对照它的 Table 2 与正文开度不一致问题
  （按正文 0.5 mm），读 Li 2025 时摘它的 H-B 修正判据原文页码。

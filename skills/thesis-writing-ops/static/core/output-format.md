# 输出契约（output-format）——每次写作任务固定回这些块

1. `Axis:` —— 一行写明四轴判定（doc_type/section/lang/stage），如
   `Axis: 正文/结果/zh/修改`。
2. `Draft:` —— 要求的正文（Markdown；进 Word 前按 SKILL.md §七构建链处理）。
3. `Section outline:` —— 全章任务时附 3–7 条段落职能大纲（每条一个职能词）。
4. `Assumptions or missing inputs:` —— 只列实质缺口（缺证据/缺算例），不凑
   文风意见；证据缺口用 `[Evidence needed: …]` 占位。
5. `Claim-evidence map:` —— 主要结论逐条
   `Claim: … | Evidence: … | Status: supported / needs evidence / inferred`。
6. `Checks:` —— 跑过 check_writing.py 则贴退出码与 Critical 数；没跑说明原因。
7. `To redirect me:` —— 一行邀请定向反馈（"指出哪段/哪条结论不对，我只改
   那里，不整体重写"）。

## 特殊任务替换

- **stage=修改（对照批注）**：`Draft:` 换成逐条回复表（意见原文 → 位置 →
  diff → 理由），格式见 references/review-and-audit.md 第一节。
- **doc_type=摘要(英)/投稿信**：输出语言切英文，先读 references/en-mode.md；
  中文注解放最后一块，解释结构选择。
- **全章重构**：额外附 `Allocation:` 表（证据分类→去向，references/ch-results.md
  第一节的六类），以及压缩前后字数对比。

## 长度纪律

- 草稿正文不注水：没有信息量的过渡句删掉；
- 任何块都不许用"我努力了/我做了"叙述——只给产物与依据。

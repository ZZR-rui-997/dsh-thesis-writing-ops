# 英文写作模式（摘要英 / 投稿信；吸收自 nature zh-to-en + chinese-author-workflow）

> 中文学位论文主链路是 zh；本文件只在 `lang=en` 时加载——学术摘要英文版、
> 投稿信、以及研究生阶段的英文论文起草。

## 一、zh-to-en：翻译意图，不翻译句法

中文笔记常常把背景/动机/方法/含义挤进一句长句。落笔前先拆：

- claim（这句话断言什么）
- evidence（凭什么）
- condition（什么条件下成立）
- comparison（和谁比）
- implication（意味着什么）
- limitation（边界在哪）

然后按目标节的语序写英文，而不是按中文句子的顺序。

## 二、常见修复表（zh-to-en 原表 + 本课题实例）

| 中文草稿模式 | 英文修复 |
|---|---|
| 先谈大背景再点对象 | 更早点名系统/问题（"grout diffusion in rough fractures" 别埋在第三行） |
| 方法列表先于研究缺口 | 缺口提前，方法靠后 |
| "显著提高"无基线 | 补对比对象，或把动词调弱（increase → tend to increase） |
| "首次/创新性"无范围 | 有边界的声明（"under the present 5 kPa pressure-driven setup"） |
| 相关写成因果 | suggests / is consistent with |
| 结果混含义 | 观察进 Results，含义进 Discussion |
| 名词重复当衔接 | 用代词或省略 |
| 逗号串联短句 | 拆句或加显式连接词 |
| 无时态（中文天然无） | 显式选：已完成实验用 past，普遍事实用 present，图表指引用 present |
| 单复数随意 | 逐名词定（fracture surfaces / the fracture surface） |
| "的…的…的"堆叠 | 拆从句或改名词短语 |
| 话题句"关于X，它…" | 主谓宾直接开头（Grout front decelerates when…） |
| 每句"本文/我们"开头 | 换主语（The front, the pressure profile, H-B aging…） |

## 三、英文摘要骨架（discovery-centred，吸收自 nature-shared nature-abstract）

1. 一句语境 + 对象（背景压到最短）；
2. 缺口一句（平行板基准失效 + 龄期缺位）；
3. 本文做了什么（spectral fracture generation + VOF grout-displacement + H-B aging, R1–R5）；
4. 核心发现 1–2 个带数字（stall distance decreases monotonically from 155.3 to
   129.6 mm as JRC increases from 6.9 to 19.9）；
5. 机理一句（grout-section pressure share → 98%）；
6. 边界一句（under a 5 kPa pressure-driven, rigid-wall setup）。

一个主 claim，1–2 个决定性支撑，可选核心数字；不放第三组数据。

## 四、投稿信（cover letter）要点

- 编辑是第一个读者：第一段说清"fit"（期刊范围）与"advance"（超出增量）；
- 三段式：fit+advance → 核心发现（≤3 数字）→ 建议 reviewer 类别与排除声明；
- 中文导师制的邮件（投中文核心/学位材料）另用礼貌式开头，不用英文套路。
- 投稿包其余材料（highlights / declarations / suggested reviewers）用的时候
  读本 skill 的 `references/submission-package.md`（2026-12-02 起本地化），
  .tex 模板在 `templates/submission/`。

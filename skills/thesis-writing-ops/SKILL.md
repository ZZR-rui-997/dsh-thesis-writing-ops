---
name: thesis-writing-ops
description: >
  中文学位论文写作的操作规程与可执行工具——接管前身写作规程的写作
  口径并吸收 nature-writing 系列（WorkBuddy 版）的核心方法论。管：每章怎么写
  （绪论/方法/结果/讨论/结论的中文学术结构）、术语一致性（Terminology Ledger）、
  论证红线（多维交叉/防御性写作/AI 痕迹）、科研诚实、参考文献核验触发、docx
  构建链。附一个只读验收器 check_writing.py。写章节、改论文正文、报数值、
  判断"这段该不该这么写"时先读。
  触发词：写章节 / 绪论怎么写 / 方法部分 / 结果讨论 / 结论 / 中文学位论文 / 研究生论文 / 术语一致性 / 术语表 / 论证红线 / 防御性
  写作 / AI 痕迹 / 学术诚实 / 查重前改写 / 报数值口径 / 这段该不该这么写 / docx 构建 / 交稿前检查 / check_writing。
metadata:
  author: 学位论文写作项目
  tags: [thesis, writing, chinese, docx, terminology, honesty]
  canonical: ~/.dsh/skills/thesis-writing-ops
  requires: []
  absorbed:
    - 前身写作规程（2026-11-25 拆解，写作口径部分）
    - nature-writing / nature-shared（WorkBuddy v1.5.0，方法论吸收；2026-12-02 能力资产对等审计，逐项登记见本目录 absorbed-registry.yaml）
    - nature-polishing（style-guardrails / phrasebank 思路；WorkBuddy 版，登记同上）
    - nature-ref-verifier（文献核验触发协议；现已装为 DSH 本地 skill）
    - nature-reviewer / nature-paper-card（审稿/深读触发指路，SKILL.md:63）
    - scipilot / humanize / humanizer / master-cai（2026-12-02 第二阶段 GitHub 高星资产级吸收，见 absorbed/ 四目录与 absorbed-registry.yaml）
---

# thesis-writing-ops — 本项目的"论文怎么写、写完怎么验"

这个 skill 干两件事：**让每个章节按正确的结构长出来**，以及**让写出来的东西能
过机械验收**。它不教通用写作理论——一切规则都来自论文写作踩过的坑、导师交代过的
口径、以及从 nature-writing 系列吸收后被本地化到"中文学位论文"语境的方法论。

## 何时加载

出现下列任一情况，先读本 skill 再动手：

- 写/改论文正文、章节结构、图注、公式、参考文献；
- 报数值、核对"已定稿"的口径；
- 判断某段该不该要（论证功能检查）；
- 生成 docx / 改构建链；
- 开题报告、摘要（中/英）、答辩稿。

插图相关不在这里——见 `thesis-figure-ops`。Fluent/PyFluent 运行见
`fluent-pyfluent-ops`。文献逐条核验的执行手册见本 skill「六、参考文献核验」。

## 路由协议（四轴，仿 nature-writing manifest，全部显式声明）

动手前先判断四个轴值，**只读命中的文件**，一行写明你的判定：

```
doc_type: 正文 | 开题 | 摘要(中) | 摘要(英) | 答辩稿 | 投稿信
section:  绪论 | 方法 | 结果 | 讨论 | 结论 | 摘要 | 全文
lang:     zh（默认） | en（仅摘要/投稿）
stage:    初稿 | 修改（对照批注） | 定稿（过验收器）
```

**stage=修改 时**：先 `check_comments_extract.py` 把批注提成台账，逐条处置
后再动笔；stage=定稿 时：docx 链四件套（②docx格式+④引用编号+⑤图表编号+
⑥查重粗筛）+ check_writing.py 全部过 0 才算定稿。

| 轴值 | 必读 |
|---|---|
| 任何 | 本 SKILL.md + `static/core/stance.md` + 对应 section fragment |
| 任何（方法论底座） | `static/core/workflow.md`（九步法） + `static/core/output-format.md`（产出七块） |
| stage=定稿 | + `scripts/check_writing.py`（先跑再交） |
| section=绪论 | `references/ch-intro.md` |
| section=结果 | `references/ch-results.md`（多维交叉表在此） |
| section=讨论 | `references/ch-discussion.md` |
| 涉及英文 | `references/en-mode.md`（吸收自 nature zh-to-en + chinese-author-workflow） |
| lang=en 投稿/英文期刊稿（fragment 级深参考） | `references/en-fragments/`（journal×5×paper_type×5×section×8×task×2 树，2026-12-02 整体拷自 nature-writing v1.5.0）+ `references/en-intro.md` / `en-method.md`（L1–L7 逻辑链+Example Bank）+ `references/en-examples/` 例库（29 文件） |
| lang=en 润色/句式 | `references/en-guardrails.md`（英文机械红线，拷自 nature-polishing style-guardrails）+ `references/en-style/` 句式五篇（phrasebank-playbook / section-moves / published-article-patterns / nat-comms-2025-diction / writing-strategy，拷自 nature-polishing v6.6.0） |
| 英文投稿包（cover letter/highlights/declarations/title page） | `templates/submission/`（.tex ×4，拷自 nature-writing）+ `references/submission-package.md`（2026-12-02 本地化，en-mode.md 第四节指此处） |
| doc_type=摘要(中) | `references/ch-abstract.md`（五句结构；2026-12-02 补齐，此前靠通用规则兜底） |
| section=方法 | `references/ch-method.md`（四类内容+隐藏自由度检查；2026-12-03 补齐缺口①） |
| section=结论 | `references/ch-conclusion.md`（四段结构+逐条回溯自检；2026-12-03 补齐缺口①） |
| docx 机械格式验收（页边距/样式/标题缩进） | `scripts/check_docx_format.py`（引擎=absorbed/audit_docx_ooxml.py，MIT；学校数值走 --profile，见 references/school-format-profile.md） |
| 参考文献顺序编码制核对 | `scripts/check_citation_order.py`（解析层=absorbed/zotdocx/analyze.py，MIT；首现顺序+文献表覆盖） |
| 图表公式编号交叉引用 | `scripts/check_xref_numbers.py`（判据=Argus 清单：跳号/重号/悬空=FAIL；未引用/前向引用=note 提示） |
| 导师批注→意见台账 | `scripts/check_comments_extract.py`（python-docx 1.2 comments + commentRangeStart/End 锚定；stage=修改 必跑） |
| 本地查重粗筛 | `scripts/check_similarity_self.py`（Winnowing 指纹，SIGMOD 2003 判据；PDF 语料用装有 pypdf 的 venv 解释器跑） |
| 验收器家族统一自测 | `scripts/tests/run_tests.py`（退出码契约 0/1/2/3，22 用例） |
| LaTeX 排版修整（仅 LaTeX 投稿管线，非 docx 链） | `references/latex-layout.md`（render→contact-sheet→三信号修法，拷自 nature-polishing） |
| 需要润色已写好的段落 | `references/polish.md`（吸收自 nature-polishing style-guardrails） |
| 中文句式不像论文（改前对照文献骨架） | `references/corpus-patterns.md`（2026-12-11 从参考文献库逐段提炼：结果段五步骨架/引言句式/英文对照/v3b→v4 改法；与 polish.md 互补——那份讲去 AI 味，这份讲像论文） |
| stage=定稿 第二道 AI 痕迹闸门 | `absorbed/scipilot/scripts/writing_lint.py`（11 类判据：AI 指纹词/机械连接器/破折号过度/模糊归因/被动语态比例+句长节奏等，输出 lint_report.json PASS/WARN/FAIL；与 check_writing.py 六类并列跑） |
| 段落 AI 腔重写 | `absorbed/humanize/scripts/ai_detector.py`（定位高风险句）+ `absorbed/humanizer/SKILL.md`（英文禁用词/句式节奏规则源）+ `absorbed/humanize/docs/rewriting-principles_CN.md`（中文重写原则） |
| 英文章节写作范例 | `absorbed/master-cai/research-paper-writing/references/`（introduction/method/abstract/conclusion/experiments 深参考）+ `absorbed/master-cai/research-paper-writing/references/examples/`（25 例文 + 4 篇导读）——en-intro/en-method 之外的补充例库 |
| doc_type=开题 或 答辩稿 | `references/proposal-defense.md`（开题八件 + 评审 rubric + 答辩 11 页结构 + Q&A 预案） |
| 审稿回复 / 模拟审稿 / 统计审查 / 深读文献 | `references/review-and-audit.md`（吸收自 nature-reviewer/nature-paper-card，触发指路原 skill） |
| 投稿前对抗式预审（论证层软检查） | `absorbed/master-cai/research-paper-writing/references/paper-review.md`（审稿人式拒稿风险清单：每条 major claim 要证据锚点，Abstract/Introduction 首查）+ `related-work.md`（相关工作章够不够新）——与 review-and-audit.md 互补：那份重流程，这份是逐条 checklist，交稿前并列跑 |
| AI 腔重写仿写素材（补充） | `absorbed/humanize/docs/examples_CN.md`（改前→改后例句）+ `absorbed/humanize/docs/social-science-patterns_CN.md`（句式模式库）——段落 AI 腔重写场景下与 rewriting-principles_CN.md 并读 |

**四轴判定不确定时**：doc_type/section 从任务描述能直接看出来，stage 默认初稿；
**不要为轴值去问用户**——猜错了用户会改。

## 一、项目坐标（写作时必须知道的事实）

- 题目（老师定）：**《高水压裂隙地层浆液扩散机制研究》**。
  旧的 CFD–DEM 题目只作方法同源背景，不再作主线。
- 五章骨架：绪论 / 裂隙几何建模 / 数值方法 / 结果 / 结论。
- 主线是 **VOF「浆推水」**：Fluent explicit + sharp，water/grout 两相，浆液
  Herschel–Bulkley。压差 5000 Pa 定位为**机理研究，完全脱离工程**（导师拍板，
  不要再拿现场 MPa 来套）。
- 两条对标文献：**Chen 2026（JRST）**——同题、照它的结构做；**Li 2025（TUST）**——
  H-B 在粗糙裂隙里的修正与判据。引用 Chen 时注意它 Table 2 的开度与正文不一致
  （按正文 0.5 mm）。

## 二、已被否决的路（别再提，省一轮）

- 网格无关性 / 形态验证**不进正文**（三档同网格，控制变量已够）；
- 重力对照**不单独成节**；堵塞**不做主线**；CFD–DEM **双向耦合不做**；
- 平行板 Bingham 解析解**不能**当验证基准（Li 2025 已证系统性偏差）；
- "高水压"不能只写在题目里——不可压刚性壁模型里绝对压力不进方程，只有压差进，
  必须给出明确表述（初始高压水 + 背压改变有效压差，或承认需流固耦合）。

## 三、术语口径（Terminology Ledger，报数/写正文先对这张表）

> 吸收自 nature-shared/core/terminology-ledger.md 的方法：**一种东西一个名字**，
> 全文不得漂移。第一次接触材料时先建 ledger，再动笔。

| 概念 | 唯一写法 | 禁止变体 |
|---|---|---|
| 生成库 | **FracGen**（驼峰 G） | fracgen、Fracgen、FRACGEN |
| 谱方法/随机场方法名 | **Spectral / Box / Gaussian**（首字母大写） | spectral（正文里）；代码取值才用小写 |
| 屈服应力 τ₀ | **τ₀ = 5.23 Pa**（Sha 2025 Table 3） | ~~5.5 Pa（图读值，已弃）~~ |
| 稠度系数 | **K = 0.221 Pa·sⁿ**（Sha 2025） | ~~0.043 / 0.35（均已弃）~~ |
| 流动指数 | **n = 0.7506**（Sha 2025） | — |
| 压差 | **Δp = 5000 Pa**（机理研究） | "5 kPa 灌浆压力"、"现场压力" |
| 浆液黏度 | **μ(t)**，Herschel–Bulkley | "Bingham"（除非引 Li 2025 对照） |
| 开度 | **b̄ = 1.6 mm**（平均）、b(x,y)（局部） | — |
| 粗糙度档 | **R1–R5**，对应 JRC 6.9–19.9 | "粗糙度等级" |
| 水力开度 | **b_h**，仅当有独立来源时写具体值 | ~~"实测 1.683/1.713"（无原始数据，已弃）~~ |
| 体积分数 | **α**，α=1 纯浆、α=0 纯水 | "浓度"、"含浆率" |
| 龄期 | **龄期 (age)**，f(age) 场 | "凝固时间" |
| 前锋 | **x_f(t)**（前锋位置）、u_f(t)（前锋速度） | "界面位置" |
| 网格 | **0.5 mm 基准网格**（R1–R5 生产档） | "粗网格" |

- 缩写**首次真正出现处**给全称（正文第一次出现，不是摘要里）。
- 舍入陷阱：显示值（0.660/0.662）与计算值（0.66021/0.66233）不可混用；由显示值
  反算比值会得到错误的 1.003（正确是 1.0040，见 `references/audited-values.md`）。

## 四、写作红线（逐句检查，违者删改）

### 4.1 学术中文底线

- 正式学术中文：**无第一人称**（"本文/作者/我们"只在必要时用"本文"）、无口语化。
- 公式必须 Word 原生 **OMML**，不能是图片或纯文本上下标。
- 单位用斜线 `x / mm`，不用 `x [mm]`（与 thesis-figure-ops 图内口径一致）。
- **变量排版（2026-12-17 用户规则）**：行文里所有**变量基字母斜体、角标正体、数字与单位间留空格**（`5 mm` 不是 `5mm`）。落盘形态 **Form E：`*b*~sub~`**（md 星号斜体 + 波浪下标，pandoc 转 docx 即 ITALIC 基字母 + SUB 正体角标，实测 2026-12-17）。细则：
  - 波浪下标基字母必须包斜体：`*L*~eq~`、`*t*~in~`、`*x*~f~`、`*σ*~s~`、`*n*~z~`；裸写 `b~eq~` 会被 check_writing.py 判据抓。
  - 保持正体不动：Δ、Σ、微分 d（`d*t*`）、自然底数 e、词形符号（lead/mismatch/age/op/sd/max）、算例 tag（F01_2k）、子图标号 (a)(b)(c)、单位与化学式（VOF/H-B/C-S）。
  - 单个希腊字母变量同样斜体：`*τ*₀`、`*μ*(t)`、`*α* = 0.5`、`*Γ*`。
  - 行文里成段的量值关系（预测式、Σ 求和式）不要用纯文本上下标硬写，改 `$..$` 数学（OMML）；公式内下标用 `\mathrm{}`：`L_{\mathrm{eq}}`、`\sigma_{\mathrm{s}}`、`t_{\mathrm{in}}`，否则 OMML 下标会跟着斜体。
  - 表头/图轴的「量 / 单位」斜线式（`Δp / kPa`）不受空格规则约束——那是量-单位标注，不是数值+单位。
- 章首写导语（问题→推理链），不点节号、不写成目录式列举；不设"本章小结"。
- **凝练与图表名（2026-12-17 用户规则）**：论文展示结论，不是课本。同一机理/约束/背景**只完整展开一次**，后文只引用不再复述解释；复述性连接词禁用（「也就是说」「换句话说」，check_writing.py 已抓）；一段只讲一个对象（一张图/一组数/一个机制），段长对齐参考论文（中位 124 字、p90 315 字，见 `references/school-ref-thesis-profile.md`），超 400 字先拆或删。图名：**名词短语 ≤30 字**（参考论文 84 条实测 10–33 字），可带（单位：mm）（t = 200 s）类后缀；**不写读图教学句**（「横轴为…纵轴为…」「浅色带为置信带」这类教人怎么看的话不进图名/图注）；子图名 (a)(b) 图内放不下时放图下方独立短行 ≤15 字；表名 ≤20 字（实测 avg 16.8）；图注在图下、表注在表上；**图内注释默认留在图内**（图例、标注该在哪就在哪），仅当注释特别多、放图内会遮挡曲线/数据时才外置到图下方——外置是遮挡对策，不是默认要求（2026-12-17 用户澄清）。

### 4.2 防御性写作（吸收自 anti-defensive-writing + nature claim discipline）

逐句检查论证功能：**只为预防审稿质疑、不推进推导/发现/机制/贡献的句子，直接删。**
常见病灶与修法：

| 病灶 | 例子 | 修法 |
|---|---|---|
| 无基线的程度词 | "显著提高/明显改善" | 加对比对象，或把动词调弱 |
| 无范围的创新声明 | "首次/创新性地" | 换成有边界的声明："在本研究设定下…" |
| 相关当因果 | "A 增大导致 B 增大"（只测了相关性） | 用"与…一致""提示"，或补机理证据 |
| 结果混意义 | 观察句里夹解释 | 观察进结果章，意义进讨论章 |
| 万能保险句 | "在工程应用中还需进一步验证"（没下文） | 删，或落实为具体边界条件 |
| 免责式限定声明 | "结论仅限该出口边界设置"（数值结果本就默认限定在自己的设置下） | 删——特意声明一句等于告诉读者"我这里有个心虚的点"；边界归局限节 |

**限定句的两种命运（2026-12-15 用户判例，第 5 章动水）**：同样的"边界设置影响"，写法不同性质完全不同——
- ❌ **免责**（正文里单独声明一句）："结论仅限该出口设置。" 这是防御，删。
- ✅ **陈述**（作为论据推进机制）："出口边界改为 wall 后 L_eq 变化 5.64%，明显小于横流引起的 16.9%，表明 L_eq 主要由横流强度控制。" 这是用敏感性对比支撑结论，留。
- 判据一句话：**这句话是"在替结论求饶"还是"在为机制供证据"？求饶→删（真缺陷进局限节）；供证据→留（给出对比数字）。**

动词校准（写结论时）：`表明/证明/证实` > `说明/反映` > `提示/可能与…有关`。
证据强度必须配得上动词强度；`首次/空前/革命性` 禁用。

**「不说输」五步链（v2026-12-12，anti-defensive-writing 原文判据；配套红线：不得隐匿已知
缺陷——不说输 ≠ 隐瞒，边界与失败照样写进局限节）**：
1. **不道歉式开头**：段落禁以" unfortunately / 遗憾的是 / 由于条件限制未能"起头；
2. **不预辩护**：结果陈述前不加"尽管如此 / 虽然有一定局限"式的让步缓冲；
3. **不过度限定**：一句话里超过一个限定状语（"在近似条件下、大致、基本"）即拆句；
4. **贡献用完成时陈述事实**，不用"尝试/初步探索了"弱化已完成的工作；
5. **局限放专门位置**（讨论章末/结论局限段），不在每节结尾顺手自我贬损。

### 4.3 AI 痕迹清单（吸收自 academic-humanizer 思路，中文语境）

- 禁"首先…其次…最后…"三段式排比开头连用超过一次；
- 禁每段都以"值得注意的是/需要指出的是"起头；
- 禁空洞总结句（"综上所述，本章介绍了…"——说了等于没说）；
- 禁把同一句话换个说法在两章各写一遍（claim repetition，见 4.5）；
- 段落长度自然分布：连续 5 段都是 3 句话 = 机器味。
- 禁元话语标签行文：正文里「角度：」「口径：」「维度：」等自指标签 + 冒号连排（AI 报告腔）。改成文献式状语：「运动学上，…；场上，…；力学上，…」或「在本口径下，…」。
- 一句最多一个冒号；冒号后不再嵌套冒号。长数字串拆成陈述句 + 证据句，各司其职。
- 判读式「由图 X 可知」是中文期刊正体，可用但一节 ≤3 次（参照 corpus-patterns.md §一）。
- 引号用弯不用直角：正式中文期刊实测只用“”（叶飞2017/阮文军2005「」0 处、“”各 4 处）；「」是港台/技术文档习惯，进学位论文即违例（corpus-patterns.md §五.5）。

**一句一判断（2026-12-15 用户判例，对范文的正确学法）**：模仿/蒸馏范文时，学的不是句子长度，
是**判断的用法**——观察范文怎么下判断、怎么用限定词、怎么在一句话里交代前提和例外。判据：
- 允许学术长句，但**一句里只能有一层判断**；两层独立判断（例：既下"A 随 B 增大"的判断，
  又下"原因是 C"的判断）→ 拆成两句，各配各的证据；
- 限定词跟着它修饰的那层判断走，拆句后各自重新检查（不许把上一句的限定词顺延到下一句）；
- 前提/例外可以和主判断同句，但必须是这层判断自己的前提例外，不是另一层判断的。
- **不写排比**（连排同构句式超过一组即拆，AI 痕迹见 4.3 首条）、**不同义反复**
  （同章内禁把同一判断换措辞重写一遍）、**术语只用 Terminology Ledger 已收的**
  （不造新词；想表达 Ledger 没有的概念，先立项补 Ledger 再行文）。
- **样本只用于校准表达习惯**（句式节奏、限定词位置、判断密度），不抄内容、不背句型——
  从范文搬来的是"怎么写"，不是"写什么"。
- **grounding 账本**（2026-12-20 吸收自 writing-beats，in-progress 降档收）："Every
  concept has to be grounded before a beat can lean on it"——每个概念要么读者带着进来
  （绪论前提），要么在更早段落铺垫过；写完一章回头查账：哪个术语先用了后定义。
  章末以论证闭环为准，不以素材用完为准（"The article ends when the journey is
  complete, not when the pile is empty."）；素材期与成稿期分离，探索中冒出的
  好提法先记进 Terminology Ledger 候选，成稿时再用。
- **载体判据**（2026-12-20 吸收自 writing-shape）：Prose carries argument; lists carry
  parallel items——论证写句子，并列项才用列表；"same shape repeats 3+ times with
  the same fields" 才值得表格化；段落撑不起自己的位置就删。

### 4.4 结论–证据对照表（每章写完自查，模板固定）

| 结论 | 角度 1 | 角度 2 | 角度 3 | 反例/边界 | 判定 |
|---|---|---|---|---|---|
| 例：5 kPa 停住是上游扼流 | 前锋速度趋零 | 浆段承担≈100% Δp | 浆液平均 μ 涨 180 倍 | 若 σ=0 形态不成立 | 成立（距离）/不成立（形态） |

### 4.5 多维交叉（用户 2026-11-12 明令，写论文与做图都适用）

**核心规则：任何一个结论，不许只靠一张图、一个指标、一次后处理。** 每条结论至少
要有 **3 条相互独立**的角度支撑，并在正文里点名角度。

可用维度（至少跨 3 类，不能同类凑数）：

| 类 | 可用的量 | 典型图 |
|---|---|---|
| 时间 | x_f(t)、u_f(t)、dx/dt 是否趋零、停时 | 前锋轨迹 + 速度衰减 |
| 空间场 | α 云图（俯视 / x–z 剖面 / y 向覆盖）、z 向分层 | 云图 + 截面平均剖面 |
| 力学 | p(x) 剖面、dp/dx、浆段压降占比 Δp_grout/Δp_total、壁面剪应力 vs τ0(age) | 压力剖面 + 占比曲线 |
| 流变 | μ(t)、表观黏度分布、龄期场 φ、f(age) | 双轴曲线 + 龄期云图 |
| 守恒/总量 | 浆液体积 ∫α dV、平均饱和度 | 体积–时间曲线 |
| 对比 | 网格、dt、σ 开/关、重力、入口 BC、域长 | 同一量的两组曲线 |
| 解析/独立 | 1D 龄期积分、L1/L2/L3 三判据、H-B Poiseuille | 数值 vs 解析叠图 |
| 统计 | 前锋位置直方图/std、指进波长谱、分位数 | 直方图 + 谱 |

硬要求：

1. **每张图必须在图注写「读法」**：这张图看的是哪个量、它为什么能支撑正文那句话。
   没有读法的图不要放。
2. **禁止伪多维**：同一份后处理出的两条曲线（如 x_f 与 u_f）只能算一个角度；
   同一算例的不同时刻也只能算一个角度。
3. **反例检查**：写结论前主动找能推翻它的算例（如 σ=0 的形态、1 mm 网格的指进、
   20 kPa 未停），并在正文写明「该结论在第 X 工况下不成立」。找不到反例要写出
   找过什么。
4. **一致性与分歧都要报**：多角度吻合时给一致性指标（差百分之几）；不吻合时
   **不许抹平**，要解释是物理原因还是方法限制。
5. **图组结构**：一个结论配 2–4 幅子图，按「现象 → 机制 → 定量」排列，不要
   四个云图并列。

## 五、科研诚实（本 skill 最重要的一条）

- **从本质出发找错**：由源码语义 + 数学定义推"应然值"，再核对论文；
  不许"读论文的数→反算→发现不符就换数"。
- **接受不完美**：模拟误差是常态，不追求零误差、不为好看改数据；写正确、
  趋势正确即可。
- 区分两类：定义/方法性错误 → 修正并说明；真实的数值/物理涨落 → **如实交代
  不确定度，保留原值**。
- 每个数都要能回溯原文：本地 PDF 逐字核对；同一指标多文献不一致时如实并列并
  说明对象，插值所得必须注明；不为凑比例引低质文献。
- **报数前先对 `references/audited-values.md`**：表里没有的去对应产物取精确值
  再算；发现表与正文不一致 → 查审计脚本，**不许**反过来改数凑正文。

## 六、参考文献核验（协议从 nature-ref-verifier 吸收；执行细节读那个 skill）

- 逐条核验走 `nature-ref-verifier`（**现已装为 DSH 本地 skill，直接触发**；
  WorkBuddy 原版 `~/workbuddy/skills/nature-ref-verifier/` 仅当本地
  skill 缺失时作后备）。协议要点：
  **Step 2.0 最便宜优先**——每条有 DOI 的先打 `api.crossref.org/works/<DOI>`，
  404 = DOI 错号，200 但字段不匹配 = DOI 张冠李戴（一次 35 条核查中 7/9 错误
  属此类）；再并行查 IEEE/ CNKI / Zotero；超 20 条按 10–15 条一组拆并行子代理。
- 写作时的红线：GB/T 7714 格式；作者全列或"等"前至少 3 人；页码用 en-dash；
  文章号含字母（101880T）不得改成数字。
- 字段级三级对比矩阵（Critical/Warning/Info）与典型错例清单在
  nature-ref-verifier 的 SKILL.md 内，不复制到这里。

## 七、docx 构建链（Word 产物，OMML 公式）

- 第 2 章构建链：改 `论文书写/output/20261016-fracture-chapter/stage2/
  formatted-生成裂隙章节.html` → 跑 `build.py`。
- **禁止 WPS 另存**（会压图、破坏转义）；要改就在 HTML/构建脚本里改。
- 产物两处 docx 须 md5 一致：章节目录一份、`~/论文工程/论文书写/` 一份。
- 公式必须 Word 原生 OMML；图注 10.5 pt 写在图下方（图内字号归 thesis-figure-ops）。
- **图片行 alt 文本必须为空**（2026-12-17 实测）：md 写 `![](路径)`，不写 `![图 4-1](路径)`——pandoc implicit_figures 会把 alt 文本自动生成一条多余图名段，与下方真实图注重复（ch4 重建前后 stub 段 10→0）；check_writing.py 已加判据。
- **md 阶段公式/编号/交叉引用三条口径（2026-12-15 实测定稿，pandoc 3.9，4 组试验解包验证）**：
  ①数学写 `$..$`/`$$..$$`，转出即原生 OMML（`\frac`/`\sqrt`/`aligned`/`cases` 实测全存活；
  aligned 的 & 对齐符转占位需 Word 微调）；②**编号禁用 `\tag{..}`**（公式存活但编号被丢弃）
  与 `{#eq..}` 标签（原样漏成字面文本）——编号用〔公式 X-n〕占位符，转 docx 后由构建链落位
  「公式居中+编号右对齐」（第 2 章现行体例）；③**图/表/式交叉引用用纯文字**（如「如图 2-1 所示」），
  编号正确性交给 `check_xref_numbers.py` + `check_doc.py` A4/A5 双向核对；md 内链 `[图2-1](#fig21)`
  转 docx 只留超链接、**目标书签 0 生成**（REF/SEQ 域完全没有），不采用。学校要域引用时再单做
  「文字→REF 域」一轮（定稿后编号不变，域价值有限）。④WPS/Word 里「公式末尾敲 `#(编号)` 回车→居中+编号右对齐」
  是公式引擎原生特性（UnicodeMath），属**编辑器行为**，md/pandoc 表达不了（其 LaTeX 对应物 `\tag` 转 docx 被丢弃，
  见②）；定稿后手工补编号可用此法，自动化复刻需样例 docx 验证 XML 结构。
- 实测证据：台账 scratch 下 `_eq_test*.docx`、`_xref_test.docx`、结论 `_eq_xref_conclusion.txt`（2026-12-15）。

## 八、代码与产物同步

- 第 2 章代码**三处必须一致**（改一处同步另两处，用 md5 核验）：
  `~/fracgen/examples/`、`~/论文工程/探究改变H还是r/geometry/`、
  `.../第2章-裂隙几何建模/代码/`。
- 独立核对脚本在 `.../geometry/audit/`（含 README 结论表）；临时脚本放同级 `_scratch/`。
- 环境细节（解释器分工/生成库 pth/依赖顺序）见
  [references/env-and-build.md](references/env-and-build.md)。
- 已审计数值见 [references/audited-values.md](references/audited-values.md)。

## 九、check_writing.py 用法（只读验收器，stage=定稿必跑）

```
python scripts/check_writing.py <正文.txt 或 .md> [--ledger references/terminology.md] [--exit-code]
```

- 机械可判六类（判据全部显式声明，不做模糊 NLP 判断）：
  ①**术语漂移**——对照 terminology.md 找禁用变体（fracgen→FracGen 等）；
  ②**缩写首现**——每个缩写的第一次出现处是否有全称；
  ③**数值对账**——正文的数是否能在 audited-values.md 找到精确值锚点（列出
  无锚点数值供人工核）；
  ④**禁用词扫描**——第一人称滥用/空洞总结句（含「综上所介绍了」变体）/万能保险句；
  ⑤**格式**——单位斜线、en-dash 页码、"本章小结"标题；数字与单位间空格（`5 mm`）、波浪下标基字母斜体（`*b*~sub~`，Form E）。判据自动跳过围栏代码块与 `$..$` 公式 span（2026-12-17 扩）。
- 输出：逐条 `[位置] 违规类型: 原文片段 → 修法`。**不自动改正文**（只读）。
- 同一段文字被多类判据同时命中时只报一条（区间重叠去重），不同短语各报各的。
- 退出码：0=全过；1=有 Critical；2=参数/文件错误；3=依赖缺失。**注意**：1 只在显式给 `--exit-code` 时作为进程退出码生效；不带该参数时脚本照常打印报告但退出码恒 0（便于人工阅读场景不误触发调用方的失败分支）。

## 十、本 skill 怎么演进

- 新坑/新口径：直接加进对应小节或 references；术语新条目进 §三 ledger 并同步
- 验收器踩坑记：2026-12-03 真稿实跑发现「式（2-1）中：fk…」符号说明行被题注正则误判为
  题注→5 式误报重号。已修（EQ_EXPLAIN_RE，check_xref_numbers.py）；教训=fixture 全用裸
  编号行，没盖住「编号行+说明文字」这一论文标准体例——新增体例样本要拿真实章节回归。
  `references/terminology.md`（check_writing 的判据文件）。
- 改了数值口径 → 同步 `references/audited-values.md` 与 MEMORY.md。
- 历史与"上次怎么定的"：读 `~/论文工程/日志/`（MEMORY.md 给人看，
  本 skill 给模型看）。
- **本 skill 是前身写作规程的继任**（2026-11-25 拆解吸收：写作口径、
  多维交叉、科研诚实、术语 ledger 全部迁入；Fluent 运行坑留在
  fluent-pyfluent-ops；插图排版由 thesis-figure-ops 接管）。前身写作规程
  已弃用，不要再加载它。

## 十一、外线技能触发表（WorkBuddy 侧已装，触发即用，不在本 skill 重实现）

以下四个 skill 已装在 `~/workbuddy/skills/`，与 DSH 侧共享同一目录
（硬链接），写章节任务碰到对应场景时**直接触发**，不要在本 skill 里重做：

| 场景（触发词） | 用哪个 | 红线接口 |
|---|---|---|
| 批量下载文献全文（"下文献/建文献库/CNKI 全文/OA 补全/SI 附件"） | `nature-downloader`（26KB：CNKI 机构访问/出版社 API/机构浏览器回退） | 只走合法渠道（无 sci-hub）；PDF 归档进 `文献\`，登记进文献台账 |
| 每日文献推送（"每天推 arxiv/关键词监控"） | `nature-literature-pipeline`（检索→六维评分→精读→推送→归档，双层 engine+cron） | 需要 cron/消息通道；评分阈值与本项目"相关"口径对齐后再开 |
| 专利（"技术交底书/专利撰写/现有技术对比"） | `nature-paper-to-patent`（中文发明专利草稿+stage gates+证据保持） | 产出交 docx 链时走 OMML 原生；先查课题组/学校专利台账防重复 |
| 全文翻译（"翻译这篇 PDF/中文对照版"） | `nature-paper-trans`（英文 PDF→中文图片型 PDF，保版式） | 图片型 PDF **不得**当正文图或当翻译稿引用；翻译稿≠文献原文，引用仍以原文为准 |

> nature-shared 的断链已于 2026-12-02 修复（core 镜像装在
> `~/.dsh/skills/nature-shared/core/`），nature-writing 的英文资产
> 也已整体拷入本 skill（见路由表英文行）——这四个外线 skill 仍按场景触发。

## 十二、自主科研闭环（ARIS 模式，未内置，设计模式可复用）

市面上的"过夜自动科研"（ARIS ★19.8k / AutoResearchClaw ★14.9k）核心不是无限制自动跑，
而是四件设计模式——与本项目 `project-dept` 项目部**互补**（项目部三层验收是人工触发，
缺机器闸门）：

1. **轮次硬上限**：ARIS improve-loop `MAX_ROUNDS=2`，注释给经验依据（Round 1 修结构
   4→6/10、Round 2 修表达 6→7/10，之后边际收益递减）——防 token 失控的闸。
2. **防谄媚审稿（fresh-thread 原则）**：每轮审稿用全新 reviewer 线程、禁续聊；ARIS 给了
   反例证据：复用线程+"上轮我们改了 X"话术会把真实 3/10 虚高成 8/10。
3. **状态 JSON 落盘**：每轮写 `REVIEW_STATE.json`（run_id/round/审稿人身份链），
   上下文压缩后可续跑。
4. **编辑白名单**：自动修稿只许动白名单文件，防"顺手重写"。

本项目若要开"自动改稿过夜跑"，按这四件在 project-dept 之上加薄层，不搬它们的
Codex/Gemini reviewer 后端依赖（本机没有）。取证全文：`项目内部台账 out/lead/_loop_fetch/`。

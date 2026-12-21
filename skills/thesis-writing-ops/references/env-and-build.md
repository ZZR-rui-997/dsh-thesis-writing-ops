# 环境、路径与构建链

## 1. 本机环境（2026-10-22 重建后的事实）

- PyCharm 项目：`~/fracgen/`
- 唯一 Python：`D:\ruanjian\Python-3.11.3`（不是系统 PATH 里的其它版本）
- 依赖：numpy 2.4.6 / scipy 1.16.3 / matplotlib 3.11.2 / scikit-gstat 1.0.24 / vedo + vtk；
  `ansys-fluent-core 0.43` 装在 `~/fracgen/.venv`
- `import fracgen` 依靠 `site-packages/fracgen_dev.pth` → `~/fracgen/src`
- 参数陷阱：`model` 只能 `smooth | linear | bilinear`（写 `iso` 直接崩且无 traceback）；
  各向同性用 `aniso=0.0`
- 依赖顺序：**先** `gen_roughness_set.py --save`，**再**跑 `verify_library.py` / `audit_end_to_end.py`
- 绘图习惯：先不加 `--save` 弹窗看，满意后再 `python xxx.py --save`

## 2. 代码三处同步（改一处必须同步另两处，用 md5 核验）

1. `~/fracgen/examples/`
2. `~/论文工程/探究改变H还是r/geometry/`
3. `~/论文工程/第2章-裂隙几何建模/代码/`

独立核对脚本：`.../geometry/audit/`（5 个脚本 + README 结论表）。
临时脚本：同级 `_scratch/`，不要混进正式目录。

## 3. 第 2 章 docx 构建链

```
~/论文工程/论文书写/output/20261016-fracture-chapter/stage2/
  formatted-生成裂隙章节.html   ← 改这里
  build.py                      ← 再跑这个
```

- 产物两处 docx 须 md5 一致：章节目录一份、`~/论文工程/论文书写/` 一份。
- **禁止 WPS 另存**：会压图、破转义；要改就在 HTML/构建脚本里改。
- 公式必须 Word 原生 OMML，不能是图片或纯文本上下标。
- **验证器纪律（v2026-12-12，吸收自 anthropics docx/pptx/xlsx skill，L3 原文抽验过）**：
  修 docx 问题一律改**生成器**（HTML/build.py/md2docx 源）再重建，禁止打开产物手改 XML/OMML
  ——手改在下一次构建即被覆盖，且绕过验证器。每轮构建后跑一遍结构验证
  （check_writing.py / check_doc.py）再声明"已修"；改了公式/数值的表，必须真实重算
  （非改显示值）后再验收（xlsx recalc.py 口径）。

## 4. Fluent / Rocky（详细操作见 fluent-pyfluent-ops 技能）

- `.msh`：坐标写**米**；每单元恰 6 面；单元段留空 `(12 (z 1 n 1 4)(\n)\n)`；
  **面法向必须指向 c0**（内部面 高编号→低编号；边界面由域外指内）。按"指向 c1"排会 100% left-handed、体积全负。
- PyFluent 走 gRPC；`fluent.exe` 需提权 → 写 bat 再 `cmd /c` 启动；连接用内网 IP + `allow_remote_host=True, insecure_mode=True`。
- `-hidden` 进程只能 `s.exit()` 清；taskkill 常被拒访。
- Rocky 三铁律：①重力手改 `(0,0,−9.81)`；②Phase 必须选**有速度的次相**（判据 Drag_Force ~1e−8 N）；
  ③初始化默认 air=1，须 `patch("fluid",(),"water",1.0)`。
- 许可：可用 12 核。

## 5. 工作日志

- 作者用 WorkBuddy 每日记录：`~/论文工程/日志/YYYY-MM-DD.md`，长期约定在同目录 `MEMORY.md`。
- 做前期盘点、找"上次怎么定的"时先读这里；新定论要回写（日志或 MEMORY.md）。
- 本 skill 与 `MEMORY.md` 有重叠是刻意的：MEMORY.md 给人看历史，本 skill 给模型看操作规程。

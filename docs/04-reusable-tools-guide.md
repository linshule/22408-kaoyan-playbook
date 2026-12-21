# 🧰 可复用工具与工程资产全景图鉴

本仓库不仅是一份个人学习笔记，更是一套**可直接克隆复用的 22408 备考工程工具集**。以下按四大类别整理全部可复用组件、所在路径与使用场景。

---

## 一、AI Agent 协同框架（`toolkit/`）

> 兼容 Antigravity、Claude Code、Codex、OpenCode、WorkBuddy，所有硬编码本机路径已全部清除并参数化。

| 组件 | 路径 | 核心能力 |
| :--- | :--- | :--- |
| **工作区总纲** | [`toolkit/AGENTS.student.md`](../toolkit/AGENTS.student.md) | 定义考生画像占位符、说话三底线、权威核题优先级、Python 核分铁律与动态看板同步协议 |
| **数二考纲守卫 Rule** | [`.agents/rules/math2-syllabus-guard.md`](../.agents/rules/math2-syllabus-guard.md) | 按需激活，严禁在数二讲解/复盘中引入数一超纲内容，锁死数二物理应用法定范围 |
| **原卷核验 Rule** | [`.agents/rules/exam-source-integrity.md`](../.agents/rules/exam-source-integrity.md) | 杜绝模型捏造题干；提供乱码 PDF 渲图 SOP、民间版数值量级 sanity check 与在线核题路由 |
| **精准可视化 Rule** | [`.agents/rules/visual-and-embed.md`](../.agents/rules/visual-and-embed.md) | 规范交互式可视化组件与紧凑具象 Mermaid（数据结构/硬件通路/协议时序/状态机），禁画臃肿思维导图 |
| **全科智能阅卷 Skill** | [`.agents/skills/exam-grader/`](../.agents/skills/exam-grader/SKILL.md) | 多模态读手写卷、四科官方评分细则（含 408 过程豁免铁律）、三位一体归档、去重式以题带面复盘与追问沉淀 |
| **数学二导师 Skill** | [`.agents/skills/kaoyan-math2/`](../.agents/skills/kaoyan-math2/SKILL.md) | 题型识别+保底通法优先+SymPy 符号验算引擎+高数/线代 11 大强化参考卡+十大高频陷阱库 |
| **408 冲刺导师 Skill** | [`.agents/skills/kaoyan-408/`](../.agents/skills/kaoyan-408/SKILL.md) | 四科速查卡、2027 完整考纲与潜伏盲区清单、王道 2027 勘误表、BOK408/CodeBrick 双通道核验与本地 OCR 工具 |
| **工科政治助手 Skill** | [`.agents/skills/kaoyan-politics/`](../.agents/skills/kaoyan-politics/SKILL.md) | 选择题三大逻辑过滤器（墓碑词/接口校验/时空刺客）、全卷 33 题一体化复盘与分析题抄材料辅助 |
| **英语阅读精讲 Skill** | [`.agents/skills/kaoyan-reading-notes/`](../.agents/skills/kaoyan-reading-notes/SKILL.md) | 将真题阅读 Part A 批量加工为“逐句翻译+词汇+语法+通俗讲解+四选项剖析”的五阶段流水线 |
| **进度规划调度 Skill** | [`.agents/skills/kaoyan-planner/`](../.agents/skills/kaoyan-planner/SKILL.md) | 动态看板读取、实时倒计时计算、初试生物钟时间块排期与里程碑自动写回 |
| **通俗教学原则 Skill** | [`.agents/skills/speak-plain-chinese/`](../.agents/skills/speak-plain-chinese/SKILL.md) | 人话先于术语、关键步不跳步、听不懂降阶重讲，附空话黑名单与前后对比样例 |
| **B 站无损伴学 Skill** | [`.agents/skills/bilibili-course-tutor/`](../.agents/skills/bilibili-course-tutor/SKILL.md) | 三通道字幕提取（官方 WBI / Protobuf / 本地 GPU Whisper 兜底）+ 带时间戳无损讲义编撰流水线（`scripts/fetch_bilibili.py`） |

---

## 二、Python & PowerShell 自动化脚本集

### 1. 数学符号计算与核分工具
- **SymPy 符号验算引擎**：[`.agents/skills/kaoyan-math2/scripts/math_solver.py`](../.agents/skills/kaoyan-math2/scripts/math_solver.py)
  - 支持 `limit`（极限）、`taylor`（泰勒展开）、`diff`（高阶导数）、`int`（不定/定积分）、`ode`（常微分方程）、`matrix`（行列式/秩/特征值/相似对角化/正定性），彻底避免手算与模型推理笔误。
- **全科自动核分脚本模板**：[`toolkit/scripts/score_verifier_template.py`](../toolkit/scripts/score_verifier_template.py)
  - 覆盖数二/408/英语二/政治四科题型结构，附带分项范围断言检查（另在 `archive/批改与错题库/` 中保留了 16 份真实模考核分脚本示例）。
- **开源前隐私与死链自检工具**：[`toolkit/scripts/sanitize_check.py`](../toolkit/scripts/sanitize_check.py)
  - 扫描本机用户名路径、本地绝对 URI 链接、手机号/Token、商业 PDF/大文件、以及全仓库 Markdown 相对路径死链，方便后来者安全公开自己的备考笔记。

### 2. 本地 PDF 检索与 OCR 工具（面向自备正版教材/题本的考生）
- [`.agents/skills/kaoyan-408/scripts/check_env.py`](../.agents/skills/kaoyan-408/scripts/check_env.py)：跨平台检测 Python 依赖、Tesseract OCR 与本地资料路径（支持 `KAOYAN_WORKSPACE` 环境变量）。
- [`.agents/skills/kaoyan-408/scripts/pdf_locate.py`](../.agents/skills/kaoyan-408/scripts/pdf_locate.py) & [`pdf_ocr_range.py`](../.agents/skills/kaoyan-408/scripts/pdf_ocr_range.py)：针对扫描版教材自动 OCR 定位目录页码并提取指定页范围。
- [`.agents/skills/kaoyan-408/scripts/jingcheng_extract.py`](../.agents/skills/kaoyan-408/scripts/jingcheng_extract.py) & [`jc_answer_index.py`](../.agents/skills/kaoyan-408/scripts/jc_answer_index.py)：按章节/年份/关键词提取文字层题本，并构建「题号 → 解析页」离线索引。

### 3. 考研英语阅读五阶段 PowerShell 处理流水线
位于 [`.agents/skills/kaoyan-reading-notes/scripts/`](../.agents/skills/kaoyan-reading-notes/scripts/)：
- `extract-docx.ps1` / `extract-reading.ps1` / `extract-2022-xijie.ps1`：切出真题阅读原文与 21–40 题；
- `cleanup.ps1`：全角标点规范化与 OCR 残影清理；
- `split-sentences.ps1` & `regenerate-pertext.ps1`：保护缩写（如 `U.S.`）按句切分并派生逐篇输入；
- `qa-check.ps1`：自动校验逐句覆盖率、五件套完整性、答案速览一致性与四选项排除规范。

---

## 三、离线互动复习与刷题网站生成器

1. **408 大纲系统贯通静态站生成器**
   - 构建脚本：[`subjects/408/system-synthesis/tools/build_site.py`](../archive/408大纲系统贯通/tools/build_site.py)
   - 自动化质检脚本：[`subjects/408/system-synthesis/tools/test_site.py`](../archive/408大纲系统贯通/tools/test_site.py)
   - 功能：将 29 篇 Markdown 讲义 + `data/mistakes_408.json`（142 张错题卡）+ 24 张 SVG 架构图批量预渲染为 100% 离线的静态复习网站（内置 Node KaTeX 预渲染、Playwright 明暗双主题 Mermaid 渲染、全文搜索索引与刷题折叠卡片）。你修改自己的 408 笔记后，一行 `python build_site.py` 即可重新生成整站。
2. **数学二 12+1 专题折叠互动刷题站**
   - 入口：[`subjects/math2/topic-error-review/00_考研数学二_错题专题大复盘_互动主页.html`](../archive/错题专题大复盘/00_考研数学二_错题专题大复盘_互动主页.html)
   - 亮点：纯静态 HTML + 离线 KaTeX，支持默认全部折叠 0 剧透盲刷、`localStorage` 自动记住个人打卡状态、暗色护眼模式切换。
3. **GitHub Pages 一站式门户**
   - 入口：[`site/index.html`](../site/index.html) —— 串联本仓库全部 4 个离线互动学习网页，在 GitHub 仓库开启 Pages 即可在线访问。

---

## 四、算法原理可视化动画工程（Remotion）

- 路径：[`subjects/408/external-sort-remotion/`](../archive/external-sort-remotion/README.md)
- 技术栈：React + TypeScript + Remotion + Python 批渲染调度（`render_all.py`）
- 内容：6 幕 93 秒 1080P 60FPS 动画源码，完整演绎 408 数据结构外部排序全章（I/O 瓶颈 → 两阶段核算 → 败者树动态重构 → 置换-选择排序冻结区 → 最佳归并树与补虚段 → 四大避坑军规）。克隆后进入该目录运行 `npm install && npm start` 即可在浏览器 Studio 逐帧预览或导出高清 MP4。

---

## 五、开箱即用的空白进度模板（`templates/`）

- [`master-study-tracker.template.md`](../templates/master-study-tracker.template.md)：空白 22408 全局状态看板 + 380+ 分值模型 + 四科真题/模拟卷打卡总表；
- [`english-writing-tracker.template.md`](../templates/english-writing-tracker.template.md)：空白英语二大小作文 30 天通关打卡表。

# 🤖 AI Agent 仓库导读与方法归纳协议 (`AGENTS.md`)

> **适用对象**：读取本仓库（`22408-kaoyan-playbook`）的任意 AI Agent（Antigravity、Claude Code、Codex、Cursor、OpenCode、WorkBuddy、Web Research Agent 等）。  
> **目录职责区分**：
> - **根目录 `AGENTS.md`（本文件）**：指导 Agent 如何高效读取本开源仓库、归纳其中的 22408 备考方法论，并协助新用户复刻；
> - **根目录 `.agents/`**：包含本工作区沉淀的全部 **3 条专业护栏 Rules + 8 大考研专属 Skills**（开箱可用，克隆即加载）；
> - **[`toolkit/AGENTS.student.md`](toolkit/AGENTS.student.md)**：供新考生复制到自己私有备考目录并重命名为 `AGENTS.md` 使用的个人备考总纲模板。

---

## 一、核心任务路由（收到用户请求时按意图分流）

### 模式 A：用户要求「阅读本项目 / 归纳备考方法 / 总结可复用工具」
按以下**最小上下文读取顺序**逐步读取，避免浪费 Token 扫描大量历史存档：

1. **全局索引**：先读 [`llms.txt`](llms.txt) 与 [`README.md`](README.md)，掌握全仓库模块边界；
2. **核心方法论**（必读）：
   - [`docs/02-subject-methodologies.md`](docs/02-subject-methodologies.md) —— 提炼数学二、408、英语二、思想政治（工科零基础）四科核心心法与防坑原则；
   - [`docs/03-replication-roadmap.md`](docs/03-replication-roadmap.md) —— 提炼四阶段复习节奏、初试生物钟时间块与高频 AI Prompt；
   - [`docs/04-reusable-tools-guide.md`](docs/04-reusable-tools-guide.md) —— 提炼全部可复用 AI Skills、Rules、Python/PS1 脚本、静态站生成器与 Remotion 动画工程；
3. **技能与规则底座**（按需深入）：
   - [`toolkit/AGENTS.student.md`](toolkit/AGENTS.student.md) 与根目录 [`.agents/rules/`](.agents/rules/)（3 条考纲/核卷/可视化护栏）；
   - 根目录 [`.agents/skills/`](.agents/skills/) 下全部 **8 个技能** 的 `SKILL.md`（`exam-grader`、`kaoyan-math2`、`kaoyan-408`、`kaoyan-politics`、`kaoyan-reading-notes`、`kaoyan-planner`、`speak-plain-chinese`、`bilibili-course-tutor`）；
4. **核心产物架构抽读**（按用户关注学科按需读取，不必全量读完）：
   - 408：[`archive/408大纲系统贯通/00_408系统贯通总控手册.md`](archive/408大纲系统贯通/00_408系统贯通总控手册.md)（前 100 行即可看懂“纵向栈 + 八大母题 + 22 项零考盲区”设计）；
   - 数学二：[`archive/错题专题大复盘/00_考研数学二_错题专题大复盘总览与复习导航.md`](archive/错题专题大复盘/00_考研数学二_错题专题大复盘总览与复习导航.md)；
   - 英语二：[`archive/英语/英语二_高分定制化写作与模板通关手册.md`](archive/英语/英语二_高分定制化写作与模板通关手册.md)；
   - 思想政治：[`archive/政治/工科生考研政治全景通关宝典_大政方针时政与史纲全时期做题指南.md`](archive/政治/工科生考研政治全景通关宝典_大政方针时政与史纲全时期做题指南.md)（目录与导言）；
5. **⚠️ 上下文过载防线（重要）**：
   - `archive/` 完整保留了作者原貌脱敏的计划表、留痕日志、全套自生成文档与 91 套数字化做题复盘（共 700+ 文件），**归纳方法论时不要全量遍历 `archive/批改与错题库/`**；仅当用户明确要求观摩具体批改报告、错题集或进度计划表的真实样张时，按需抽读 1~2 篇即可。

### 模式 B：用户要求「帮我复刻这套路线 / 搭建我自己的 22408 备考工作区」
引导并协助用户执行以下 5 步，**不要直接把用户个人隐私写进本参考仓库**：
1. 在独立私有目录（例如 `my-22408/`）创建用户的个人备考工作区；
2. 复制根目录 `.agents/`（3 条 Rules + 8 大 Skills）与 `toolkit/AGENTS.student.md`（重命名为 `AGENTS.md`）到用户工作区根目录；
3. 复制 `templates/master-study-tracker.template.md` 与 `templates/english-writing-tracker.template.md` 到用户工作区；
4. 询问用户的 **初试日期、目标总分、四科当前基础、每日可用学习时长**，替用户定制其个人 `AGENTS.md` 中的考生画像与首周可执行计划；
5. 提醒用户参考 [`docs/05-resources-and-errata.md`](docs/05-resources-and-errata.md) 自备正版教材/真题，并运行 `check_env.py` 检查 Python 依赖。

---

## 二、向用户归纳本项目方法论时的推荐结构

向人类用户总结或讲解本项目时，聚焦以下 **5 个可迁移的核心设计思想**（避免堆砌个人历史分数）：
1. **五步工程化学习闭环**：第一性原理理解 → 全真闭卷暴露 → 严判口径归因（程序核分）→ 0 剧透盲刷回炉（纯题本 + 折叠 HTML）→ 考纲盲区防过拟合扫盲；
2. **四科差异化攻坚策略**：数二“通法优先 + 病灶四级闭环 + 严守数二考纲”；408“纵向栈 + 八大母题 + 17 年频次零考红宝书 + 去重式以题带面”；英二“四级词乐高大一统骨架 + 限时手写排雷”；工科政治“三大逻辑过滤器 + 纯帽子直给 + 抄材料保均分”；
3. **AI 协同防翻车护栏**：官方答案高于 AI 推导、Python/SymPy 强制验算核分、乱码 PDF 渲图直读、B 站网课三通道无损提取（`bilibili-course-tutor`）、按需触发 Rules 控制上下文膨胀、通俗降阶讲解（人话先于术语、不跳步）；
4. **资产工程化复用**：高频复习物沉淀为纯文本 Markdown + 离线 KaTeX 互动静态站 + 可复跑的 Python/PS1/Remotion 脚本，彻底替代低效手抄笔记；
5. **低门槛复刻性**：通过根目录 `.agents/`、`toolkit/`、`templates/` 与 `docs/03-replication-roadmap.md`，任何考生都能在 15 分钟内低成本搭建同款系统。

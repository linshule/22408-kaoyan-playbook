# 🎓 22408 考研初试开源备考方法论与 AI 协同工作流

> **一套可直接复刻的 22408（101 政治 + 204 英语二 + 302 数学二 + 408 计算机综合）初试工程化备考系统。**  
> 本仓库面向下一届考研人与 AI 辅助学习使用者，提供**全科可复用的方法论体系、直接内置于根目录 `.agents/` 的全套 8 大考研专属 Skills + 3 条考纲/核卷护栏 Rules、开箱即用的空白进度模板，以及 4 套纯静态离线互动复习网站**。

---

## 一、这套备考体系解决什么问题？

传统 22408 备考最常见的四大内耗：
1. **数学二**：只刷题不建病灶，反复在同类证明起点、计算滑手和数一超纲内容上浪费时间；
2. **408**：四门课知识点极碎、教材勘误多、统考口径常与工业界不同，刷完真题后容易“对熟题过拟合”，遇到考纲冷门盲区直接失守；
3. **英语二**：套用千篇一律且充斥生僻词的模板，考场高压限时下频繁拼错、漏审题干或语法翻车；
4. **思想政治（工科零基础）**：把选择题当成死记硬背任务，看不到题干材料里的逻辑推演规律，也不知如何用最低背诵成本稳住分析大题。

本项目的核心思路是 **“工程化闭环 + AI 深度协同”**——把 AI 从普通的“一问一答聊天框”，改造成**严格守考纲、会用 Python/SymPy 验算、会按官方细则批改、会沉淀错题病灶、会同步进度看板**的个人备考工作台：

```mermaid
flowchart LR
    A["1. 第一性原理理解<br/>人话先于术语 · 关键步不跳步"] --> B["2. 全真闭卷暴露<br/>对齐初试时段 · 拒绝边看答案边做"]
    B --> C["3. 严判口径归因<br/>Python 核分 + 草稿还原在哪步想岔"]
    C --> D["4. 0 剧透盲刷回炉<br/>纯题盲刷本 + 折叠互动 HTML + 专题三刷"]
    D --> E["5. 防过拟合扫盲<br/>考纲零考红宝书 + 勘误排雷 + 考前减负"]
```

---

## 二、四大学科核心方法速览

完整方法论拆解见 [`docs/02-subject-methodologies.md`](docs/02-subject-methodologies.md)：

| 科目 | 核心备考策略 | 配套内置 AI 技能与规则 |
| :--- | :--- | :--- |
| **数学二 (302)** | **识别信号 → 核心思想 → 保底通法优先**（巧法必标适用与失效条件）；严守数二考纲不碰数一超纲项；建立「全真模考 → 失分病灶档案 → 12 专题纯题盲刷/折叠 HTML → 二刷三刷与硬错题自组卷」四级错题闭环；高难模拟卷灵活采用“50 分钟选填闭卷 + 大题带做”。 | [`.agents/skills/kaoyan-math2/`](.agents/skills/kaoyan-math2/SKILL.md) · [`.agents/rules/math2-syllabus-guard.md`](.agents/rules/math2-syllabus-guard.md) |
| **408 统考** | 跳出四科章节割裂，用**“从硅到应用”纵向栈 + 八大底层母题（M1–M8）**打通跨科综合大题接缝；概念判断先核 408 官方口径与王道勘误；用 17 年真题频次实证锁定 **22 项考纲零考盲区** 防偷袭；套卷复盘采用**去重式“以题带面” + 防过拟合自问自答**。 | [`.agents/skills/kaoyan-408/`](.agents/skills/kaoyan-408/SKILL.md) · [`.agents/rules/exam-source-integrity.md`](.agents/rules/exam-source-integrity.md) |
| **英语二 (204)** | 客观题靠逐句精读与干扰项错因分类锁死底盘；翻译与作文统一按**严判区高标准**校准；放弃生僻词模板，推行**“初中/四级核心词 + 乐高大一统骨架”**（大作文 10 句母版二三段全题型通用，小作文 11 类共享 7 句铁框架 + 复合题前置贴纸法），考前务必限时手写排雷。 | [`.agents/skills/kaoyan-reading-notes/`](.agents/skills/kaoyan-reading-notes/SKILL.md) · [`.agents/skills/exam-grader/`](.agents/skills/exam-grader/SKILL.md) |
| **思想政治 (101)** | 专为工科生/零基础设计：把选择题拆成**三大逻辑过滤器（极端墓碑词 / 主体接口类型校验 / 时空刺客门限）** + 诚实识别纯帽子题给极简锚点；分析大题走**“原理定位 + 审题划刀 + 材料同义改写 + 热词踩点”**低背诵保均分路线。 | [`.agents/skills/kaoyan-politics/`](.agents/skills/kaoyan-politics/SKILL.md) · [`.agents/skills/bilibili-course-tutor/`](.agents/skills/bilibili-course-tutor/SKILL.md) |

---

## 三、🤖 给 AI Agent 的读取与方法归纳指南 (For AI Agents)

本项目专门为 **Antigravity、Claude Code、Codex、Cursor、OpenCode、WorkBuddy** 等 AI Agent 做了结构化设计——打开本仓库即可自动识别根目录 [`.agents/`](.agents/) 下的全部 **3 条专业 Rules + 8 大考研 Skills**，并可通过根目录 [`AGENTS.md`](AGENTS.md) 与 [`llms.txt`](llms.txt) 高效读取与归纳全套方法论。

- **推荐 Agent 最小上下文读取顺序**（避免直接遍历 `archive/` 撑爆上下文）：
  1. [`README.md`](README.md) & [`llms.txt`](llms.txt) —— 建立全库架构与能力边界
  2. [`docs/02-subject-methodologies.md`](docs/02-subject-methodologies.md) —— 提取四科核心学习方法与防坑原则
  3. [`docs/03-replication-roadmap.md`](docs/03-replication-roadmap.md) —— 提取四阶段复刻节奏、生物钟作息与高频交互口令
  4. [`docs/04-reusable-tools-guide.md`](docs/04-reusable-tools-guide.md) & [`toolkit/AGENTS.student.md`](toolkit/AGENTS.student.md) —— 提取全部可复用工具与工作区协同总纲
  5. 按需阅读根目录 `.agents/rules/*.md` 与 `.agents/skills/*/SKILL.md`（仅在需要查看真实落盘样例时，再按需抽读 `archive/` 中的代表文件）

### 一键丢给你的 AI Agent（直接复制使用）

**场景 A · 让 Agent 读懂本项目并为你归纳方法论：**
> 请按仓库根目录的 `AGENTS.md` 和 `llms.txt` 指示读取本项目，归纳其中的 22408 四科学习方法、防过拟合策略以及 `.agents/` 中 8 大 Skills 与 3 条 Rules 是如何协同工作的，再结合我目前的备考基础（填写你的现状）给出一份可落地的建议。

**场景 B · 让 Agent 帮你搭建属于你自己的 22408 备考工作区：**
> 请参考本项目的 `docs/03-replication-roadmap.md`、`.agents/`、`toolkit/` 和 `templates/`，帮我在一个独立的个人工作目录中初始化一套我自己的 22408 备考工作区：复制 `.agents/`、定制 `AGENTS.md` 与空白进度表模板（我的目标初试日期是 YYYY-MM-DD，当前进度是……），然后列出我本周最应该先做的 3 件事。

---

## 四、🚀 3 步快速复刻这套学习路线

1. **读懂方法论与外部资料清单**：
   - 先读 [四科备考方法论](docs/02-subject-methodologies.md) → 再读 [从零复刻路线图](docs/03-replication-roadmap.md) → 参考 [正版书单与免费核题渠道](docs/05-resources-and-errata.md)（含 BOK408档案室、CodeBrick 等公开核题通道与 2027 王道勘误）。
2. **搭建你自己的私有备考工作区**（详见 [`toolkit/README.md`](toolkit/README.md)）：
   ```bash
   # 1. 创建你自己的私有备考目录（与本开源参考库隔离）
   mkdir -p my-22408/tracker my-22408/exam-records

   # 2. 复制全套 3 条护栏 Rules + 8 大考研 Skills，以及学生版工作区总纲
   cp -r .agents my-22408/
   cp toolkit/AGENTS.student.md my-22408/AGENTS.md

   # 3. 复制空白进度看板与英语写作打卡模板
   cp templates/master-study-tracker.template.md my-22408/tracker/master-study-tracker.md
   cp templates/english-writing-tracker.template.md my-22408/tracker/english-writing-tracker.md

   # 4. 安装 Python 辅助依赖（SymPy 验算 / 自动核分 / PDF 处理）
   pip install sympy numpy pypdf pymupdf pillow pytesseract pdf2image
   ```
3. **直接打开纯静态离线互动学习站**（零后端，双击即用，也支持 GitHub Pages 在线访问）：
   - 🌐 [**一站式离线互动学习中心 (`site/index.html`)**](site/index.html)
     - 💻 [408 大纲系统贯通 · 30 页离线复习站](archive/408大纲系统贯通/web/index.html)
     - 📐 [数学二 12+1 专题折叠互动刷题站](archive/错题专题大复盘/00_考研数学二_错题专题大复盘_互动主页.html)
     - 🧭 [数学二几何与物理应用全考纲建模宝典](archive/数学二_常用反例与速查/考研数学二_几何与物理应用全考纲公式与建模宝典.html)
     - 📕 [工科生政治大题抄材料终极实战网页版](archive/政治/2027考研政治大题抄材料终极实战教程_网页阅读版.html)

---

## 五、🧰 仓库目录结构与全套可复用工具

```text
22408-kaoyan-playbook/
├── README.md                    # [本页] 面向后来者与 AI Agent 的项目总入口
├── AGENTS.md                    # AI Agent 读库、方法归纳与协助复刻的操作协议
├── llms.txt                     # 机器可读全库索引与最小上下文读取清单
├── LICENSE                      # MIT 开源协议
│
├── .agents/                     # 🤖 本工作区完整 3 条专业 Rules + 8 大考研 Skills（克隆即用）
│   ├── rules/                         # math2-syllabus-guard / exam-source-integrity / visual-and-embed
│   └── skills/                        # exam-grader / kaoyan-408 / kaoyan-math2 / kaoyan-planner /
│                                      # kaoyan-politics / kaoyan-reading-notes / speak-plain-chinese /
│                                      # bilibili-course-tutor（B站课程三通道字幕提取与无损讲义编撰）
│
├── docs/                        # 📖 系统方法论、复刻路线图与工具图鉴
│   ├── 01-preparation-journey.md      # 120 天全周期推进复盘与关键实战经验（参考案例）
│   ├── 02-subject-methodologies.md    # 数二 / 408 / 英二 / 工科政治四科核心方法论
│   ├── 03-replication-roadmap.md      # 四阶段复刻路线图、初试生物钟作息与高频 Prompt 库
│   ├── 04-reusable-tools-guide.md     # 8 大 Skills、3 条 Rules、脚本、建站器与动画工程全览
│   └── 05-resources-and-errata.md     # 外部正版参考书单、免费核题通道与 2027 王道勘误索引
│
├── templates/                   # 📋 给后来者的空白进度与打卡模板
│   ├── master-study-tracker.template.md     # 空白 22408 全科进度看板模板
│   └── english-writing-tracker.template.md  # 空白英语二写作 30 天打卡模板
│
├── toolkit/                     # 🛠️ 多平台接入说明、学生版总纲模板与独立脚本
│   ├── README.md                      # Antigravity / Claude Code / Codex / OpenCode / WorkBuddy 适配指南
│   ├── AGENTS.student.md              # 复制到个人备考目录即可生效的通用总纲模板
│   └── scripts/                       # 通用四科核分脚本模板 + 开源前隐私/死链自检工具
│
├── site/                        # 🌐 离线互动学习中心统一门户（支持 GitHub Pages）
│   └── index.html
│
└── archive/                     # 🗄️ [完整原貌存档] 个人初试计划表、留痕日志、全部自生成文档与做题记录
    └── README.md                      # 按原工作区目录结构完整脱敏保留，供感兴趣者自行查阅参考
```

---

## 六、版权与免责声明

1. **不含商业原件**：本仓库**不包含**任何商业辅导书 PDF、扫描版电子书、真题/模拟卷原件扫描图、个人手写照片或原始视频字幕文件；配套教材与真题请参考 [`docs/05-resources-and-errata.md`](docs/05-resources-and-errata.md) 自行通过正版或官方公开渠道获取。
2. **非商业学习共享**：`archive/` 中部分结合公开课程或教材整理加工的个人学习笔记与错题复盘，仅供个人学习与非商业考研经验交流参考；如涉及权益问题，请通过 Issue 联系，我们将第一时间配合处理。
3. **开源许可**：本项目全部原创方法论文档、`.agents/` 技能与规则配置、Python/PowerShell 工具脚本、静态站生成器与 Remotion 动画源码均采用 [MIT License](LICENSE) 开源，欢迎 Star、Fork 并改造成适合你自己的备考系统。

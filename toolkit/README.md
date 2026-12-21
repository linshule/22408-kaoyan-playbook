# 🛠️ 22408 考研 AI 协同工具箱接入指南 (`toolkit/` + `.agents/`)

本仓库将全部 **3 条专业护栏 Rules** 与 **8 大考研专属 Skills** 直接放在仓库根目录 **[`.agents/`](../.agents/)**（克隆本仓库用 AI IDE 打开即可直接加载使用），并在本目录提供面向新考生的**通用工作区总纲模板 (`AGENTS.student.md`)** 与**独立通用 Python 脚本 (`scripts/`)**。

---

## 一、全部内置 Skills 与 Rules 清单（根目录 `.agents/`）

```text
.agents/
├── rules/                           # 3 条按需触发专业护栏（不占常驻上下文）
│   ├── math2-syllabus-guard.md      # 数二考纲红线：严禁引入数一独有超纲内容
│   ├── exam-source-integrity.md     # 原卷真实性校验、乱码渲图与民间版参数勘误
│   └── visual-and-embed.md          # 精准可视化守则：交互图解 + 紧凑具象 Mermaid
└── skills/                          # 8 个高密度考研专属 Skills
    ├── exam-grader/                 # 全科手写卷智能批改、采点评分、Python 核分与三位一体复盘
    ├── kaoyan-math2/                # 数二解题 + SymPy 符号验算引擎 (scripts/math_solver.py)
    ├── kaoyan-408/                  # 408 冲刺 + 27 考纲盲区 + 王道勘误 + PDF 定位/OCR 工具
    ├── kaoyan-politics/             # 工科生零基础政治三大逻辑过滤器 + 大题保均分辅助
    ├── kaoyan-reading-notes/        # 英语真题阅读 Part A 逐句精讲 PowerShell 自动化流水线
    ├── kaoyan-planner/              # 动态进度总控、初试生物钟时间块与里程碑同步
    ├── speak-plain-chinese/         # “人话先于术语、不跳步、听不懂降阶重讲”教学原则
    └── bilibili-course-tutor/       # B 站网课三通道字幕提取（WBI/Protobuf/GPU Whisper）+ 无损讲义编撰

toolkit/
├── AGENTS.student.md                # 复制到你个人备考目录并重命名为 AGENTS.md 的通用总纲模板
└── scripts/
    ├── score_verifier_template.py   # 四科通用试卷核分校验脚本模板（杜绝心算失误）
    └── sanitize_check.py            # 隐私脱敏与死链自检工具（方便你日后安全开源自己的笔记）
```

---

## 二、3 分钟快速部署到你的个人备考目录

假设你的私有备考文件夹为 `my-22408/`：

```bash
# 1. 复制全套 3 条 Rules + 8 大 Skills 以及学生版总纲模板
mkdir -p my-22408/tracker my-22408/exam-records
cp -r .agents my-22408/
cp toolkit/AGENTS.student.md my-22408/AGENTS.md

# 2. 复制空白进度与英语写作打卡模板
cp templates/master-study-tracker.template.md my-22408/tracker/master-study-tracker.md
cp templates/english-writing-tracker.template.md my-22408/tracker/english-writing-tracker.md
```

### 安装 Python 运行环境（推荐 Python 3.11+）
```bash
pip install sympy numpy pypdf pymupdf pillow pytesseract pdf2image
# 如需使用 bilibili-course-tutor 的 GPU 语音转写通道，额外安装：
# pip install yt-dlp faster-whisper
```
> 若需对扫描版 PDF 进行 OCR，请额外安装 [Tesseract-OCR](https://github.com/tesseract-ocr/tesseract)（含中文语言包 `chi_sim`）及 Poppler，并加入 `PATH`（或设置环境变量 `TESSERACT_CMD`）。

### 多 AI Agent 平台适配说明

| AI 平台 / 工具 | 接入方式 |
| :--- | :--- |
| **Antigravity** | 原生直接读取工作区根目录 `AGENTS.md`、`.agents/rules/` 与 `.agents/skills/`，零额外配置。 |
| **Claude Code** | 将 `AGENTS.student.md` 复制为 `CLAUDE.md`，将 `.agents/skills/` 同步至 `.claude/skills/` 即可。 |
| **Codex / OpenCode** | 原生识别 `AGENTS.md` 与 `.agents/skills/`（各技能已带 `agents/openai.yaml` 元数据）。 |
| **WorkBuddy** | 原生识别 `AGENTS.md`，将 `.agents/skills/` 单向复制至 `.workbuddy/skills/` 即可。 |

---

## 三、常用脚本命令速查

```bash
# 1. 数学二符号计算核验（极限 / 泰勒 / 求导 / 积分 / 微分方程 / 矩阵特征值）
python .agents/skills/kaoyan-math2/scripts/math_solver.py limit "(sin(x)-x)/x**3"
python .agents/skills/kaoyan-math2/scripts/math_solver.py taylor "cos(x)" -n 6
python .agents/skills/kaoyan-math2/scripts/math_solver.py matrix "[[2,-1],[-1,2]]"

# 2. 检查数学二 / 408 本地运行环境
python .agents/skills/kaoyan-math2/scripts/check_env.py
python .agents/skills/kaoyan-408/scripts/check_env.py

# 3. 提取 B 站网课无损字幕底稿（三通道自动降级）
python .agents/skills/bilibili-course-tutor/scripts/fetch_bilibili.py "<URL_OR_BVID>" "output.md"

# 4. 通用试卷自动核分模板
python toolkit/scripts/score_verifier_template.py --subject math2

# 5. 开源前隐私与死链扫描
python toolkit/scripts/sanitize_check.py /path/to/your-public-repo
```

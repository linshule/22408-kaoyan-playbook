# 408 本地资料索引、页码映射与 OCR 手册

> 本参考文件从 `kaoyan-408/SKILL.md` 拆分而来，仅在需要查阅本地 PDF 教材、竟成真题分类做题本、Beokayy 导图、CodeBrick 链接或运行 OCR/提取脚本时按需读取。

---

## 1. Python 与 OCR 环境
- **解释器**：统一使用 `py -3.11`（`python`），已预装 `pypdf`、`PyMuPDF (fitz)`、`pytesseract`、`Pillow`、`pdf2image`；系统已装 `Tesseract-OCR 5.4 + chi_sim`（`C:\Program Files\Tesseract-OCR\tesseract.exe`）。
- **环境自检**：`py -3.11 scripts/check_env.py`（相对于 `kaoyan-408` 技能目录）。
- **代理（如需访问外网受限站点）**：`http://127.0.0.1:7890`。

---

## 2. 预置脚本速查（相对路径 `scripts/`）
```powershell
# 1. 环境自检
py -3.11 scripts/check_env.py

# 2. 定位王道章节习题书页号
py -3.11 scripts/pdf_locate.py "<WORKSPACE>/计算机组成原理\2027计算机组成原理_高清带书签版.pdf" "5.3"

# 3. OCR 指定 PDF 页码范围（传入 1-based PDF 页码 = 书页号 + 12）
py -3.11 scripts/pdf_ocr_range.py "<WORKSPACE>/计算机组成原理\2027计算机组成原理_高清带书签版.pdf" 226 227 --keyword "10."

# 4. 提取竟成真题分类做题本（文字层，秒级）
py -3.11 scripts/jingcheng_extract.py --subject {ds|co|os|cn} --chapter N [--year 年份] [--keyword 关键词]

# 5. 秒查竟成 26 版解析（查预建索引 references/jc_answer_index.json）
py -3.11 scripts/jc_answer_index.py --lookup {ds|co|os|cn} {章} {题号}
```
> **注意**：`jc_answer_index.py` 重建索引时不可并行运行（JSON 会互相覆盖）。`lookup` 输出的页码为 0-based `fitz` 索引；传入 `pdf_ocr_range.py` 时加 1；对应书页号 = 索引 - 5。

---

## 3. 本地 408 核心资料库路径

### (1) 历年统考真题原卷与解析
- 目录：`<WORKSPACE>/408真题及解析（09-25）\`（含 `408真题（2009-2023）\`、`408解析（2009-2023）\`、`408真题及解析（2024）\`、`408真题及解析（2025）\` 及 `408真题2009-2026-A4 竖版试卷-勘误修订版.pdf`）
- 考纲：`<WORKSPACE>/408考纲与勘误\27考研408大纲.pdf` 与 `references/syllabus_2027.md`
- 跨科系统讲义：`<WORKSPACE>/408大纲系统贯通\`
- 王道 2027 官方勘误：`references/wangdao_2027_errata.md` / `<WORKSPACE>/408考纲与勘误\2027王道书官方最新勘误汇总.md`

### (2) 王道 2027 教材 PDF（扫描版，四科实测偏移均为 `PDF页码 = 书页号 + 12`）
| 科目 | PDF 路径 | 页数 | 已验证锚点 | 详细映射表 |
| :--- | :--- | :---: | :--- | :--- |
| 数据结构 | `<WORKSPACE>/数据结构\2027数据结构_高清带书签版.pdf` | 404 | PDF 51 = 书页 39（2.3 习题） | `references/data-structures.md` |
| 计组 | `<WORKSPACE>/计算机组成原理\2027计算机组成原理_高清带书签版.pdf` | 340 | PDF 213 = 书页 201（5.1 习题） | `references/computer-org.md` |
| 操作系统 | `<WORKSPACE>/操作系统\王道2027操作系统-高清带书签.pdf` | 372 | PDF 63 = 书页 51（2.1 习题） | `references/os.md` |
| 计算机网络 | `<WORKSPACE>/计算机网络\2027计算机网络_高清带书签版.pdf` | 316 | PDF 163 = 书页 151（4.2 习题） | `references/networks.md` |

- **OCR 实用要点**：DPI 至少 `200`（习题/小字用 `200~300`）；若 PDF 页码与书页号略有漂移，先看页眉回验书页号；若 OCR 识别中文带空格导致 `--keyword` 搜不到，直接整页输出或改用 `fitz` 渲 PNG 多模态直读（往往比 Tesseract 更准更快）。

### (3) 竟成 408 真题考点分类做题本（`<WORKSPACE>/竟成408 - 真题考点分类做题本\`）
- 规则：题本为文字层（页号 = PDF 0-based 索引）；26 版解析为扫描版（`解析 PDF 0-based 索引 = 书页号 + 5`）。

| 科目 | 题本 PDF（`题本\`） | 章节起始页 | 26 版解析起始页 |
| :--- | :--- | :--- | :--- |
| DS | `竟成408真题考点分类 - 数据结构.pdf`（91页） | 1=2｜2=5｜3=16｜4=25｜5=41｜6=60｜7=76 | 书页 2 = PDF 7 |
| CO | `竟成408真题考点分类 - 计算机组成原理.pdf`（99页） | 1=2｜2=8｜3=21｜4=47｜5=60｜6=82 | 书页 71 = PDF 76 |
| OS | `竟成408真题考点分类 - 操作系统.pdf`（91页） | 1=2｜2=11｜3=44｜4=66｜5=80 | 书页 132 = PDF 137 |
| CN | `竟成408真题考点分类 - 计算机网络.pdf`（64页） | 1=2｜2=6｜3=13｜4=27｜5=46｜6=57 | 书页 188 = PDF 193 |

### (4) Beokayy26 强化导图与四科学习文档
- 导图目录：`<WORKSPACE>/Beokayy26强化导图\`（绝大多数为文字层，已整理进 `references/phase2-*.md`；速查手册在 `<WORKSPACE>/Beokayy26速查手册\`）。
- 四科学习文档：`<WORKSPACE>/数据结构\学习文档\`、`计算机组成原理\学习文档\`、`操作系统\学习文档\`、`计算机网络\docs\`。

---

## 4. 模块与 `phase2` 参考卡路由表
| 涉及考点/模块 | 参考卡 | 竟成对应章 |
| :--- | :--- | :--- |
| 复杂度 / 线性表 / 树 / 图 / 查找 / 排序 | `references/phase2-ds.md`（M1~M6） | DS 第 1~7 章 |
| 计组概述 / 数据表示 / 存储系统 / 指令与 CPU / 总线 IO | `references/phase2-co.md`（M1~M5） | CO 第 1~6 章 |
| OS 概述 / 进程调度 / PV 与死锁 / 内存管理 / 文件系统 / IO | `references/phase2-os.md`（M1~M6） | OS 第 1~5 章 |
| 物理层 / 数据链路层 / 网络层 / 传输层 / 应用层 | `references/phase2-cn.md`（M1~M5） | CN 第 1~6 章 |

---

## 5. 在线核验参考源（按需使用）
- **BOK408档案室（408 原卷与答案核对，2009~2026）**：[`https://zhenti.beokayy.club/`](https://zhenti.beokayy.club/)（收录 2009~2026 共 18 个年份 846 道真题，SSR 页面无需登录即可直读题干、选项、重绘 SVG/PNG 题图 `/content-images/...` 与参考答案，部分题附 B 站解析视频链接）：
  - **整卷原卷与答案核对**：`https://zhenti.beokayy.club/paper/{年份}`（支持题号锚点 `#YYYY-NN`，如 `#2023-43`）
  - **单题原题与答案核对**：`https://zhenti.beokayy.club/question/{年份}-{两位题号}`（题号 01~47 补零，如 `/question/2026-43`）
- **CodeBrick 码砖**：`https://www.codebrick.tech/practice/`（真题静态页格式：`https://www.codebrick.tech/exam-408/q/cn/{年份}/{题号}.html`，可视化总页：`/visual-index.html`；注意部分年份/题号可能返回概览页，此时结合 BOK408档案室与全网多源交叉核验）。
- **常用多源检索站点**：王道论坛、希赛网（educity.cn）、计算机考研杂货铺（csgraduates.com）、考试宝（kaoshibao.com）。检索时限定「考研 408」语境，避免拿工业界 RFC / Linux 内核实现直接套考研教材口径。

# kaoyan-408 脚本说明

所有脚本统一使用 `py -3.11`（即 `python`）。先运行 `check_env.py` 确认环境。

## check_env.py

环境自检：Python 包、Tesseract、临时目录、本地 408 资料、竟成索引。

```powershell
py -3.11 scripts/check_env.py
```

## jingcheng_extract.py

从竟成题本 PDF（文字层）提取题目，支持按年份/关键词过滤。

```powershell
py -3.11 scripts/jingcheng_extract.py --list
py -3.11 scripts/jingcheng_extract.py --subject ds --chapter 5
py -3.11 scripts/jingcheng_extract.py --subject ds --chapter 5 --year 2013
py -3.11 scripts/jingcheng_extract.py --subject os --chapter 2 --keyword 信号量
```

> 题号已兼容内嵌在章节标题行的情况（如 `(1)【2013】`）。

## jc_answer_index.py

竟成解析26版「题号→PDF页」索引的构建与查询。

```powershell
py -3.11 scripts/jc_answer_index.py --show
py -3.11 scripts/jc_answer_index.py --lookup ds 5 10
py -3.11 scripts/jc_answer_index.py --subject co --chapter 3   # 构建/更新某章
```

> lookup 输出的 `pdf` 是 fitz 0-based 页索引；若需用 `pdf_ocr_range.py` 翻页，参数传 `pdf + 1`。

## pdf_locate.py

在王道扫描版 PDF 中定位章节习题/答案的书页号。

```powershell
py -3.11 scripts/pdf_locate.py "<WORKSPACE>/计算机组成原理\2027计算机组成原理_高清带书签版.pdf" "5.3"
```

## pdf_ocr_range.py

对扫描版 PDF 指定页码范围做 OCR，输出到 `C:\WINDOWS\TEMP\opencode\ocr_output.txt`。

```powershell
py -3.11 scripts/pdf_ocr_range.py "<WORKSPACE>/数据结构\2027数据结构_高清带书签版.pdf" 226 227 --keyword "10."
```

> 页码为 PDF 页码（1-based）；页眉回验后再确认书页号。

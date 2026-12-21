#!/usr/bin/env python3
"""Static site generator for <WORKSPACE>/408大纲系统贯通."""

from __future__ import annotations

import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.parse
from dataclasses import dataclass
from typing import Any

from bs4 import BeautifulSoup, NavigableString, Tag
import markdown_it
from pygments import highlight as pygments_highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name, TextLexer

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"
ASSETS_DIR = WEB_DIR / "assets"
IMAGES_SRC = ROOT_DIR / "images"
IMAGES_DST = ASSETS_DIR / "images"
MISTAKE_IMGS_SRC = IMAGES_SRC / "mistakes"
MISTAKE_IMGS_DST = ASSETS_DIR / "mistake_imgs"
MISTAKES_JSON_PATH = ROOT_DIR / "data" / "mistakes_408.json"
_REPO_KATEX = ROOT_DIR.parent / "错题专题大复盘" / "_assets" / "katex"
KATEX_SRC = pathlib.Path(os.environ.get("KATEX_SRC", str(_REPO_KATEX)))
KATEX_DST = ASSETS_DIR / "katex"
KATEX_JS = KATEX_SRC / "katex.min.js"
_MERMAID_ENV = os.environ.get("MERMAID_RUNTIME", "")
MERMAID_RUNTIME = pathlib.Path(_MERMAID_ENV) if _MERMAID_ENV else None
SCRATCH_DIR = ROOT_DIR / "scratch"


@dataclass
class DocSpec:
    filename: str
    slug: str
    badge: str
    short_title: str
    group: str
    subject: str


GROUPS = [
    ("prep", "考前防爆四件套 & 序章"),
    ("ds", "横向语言 · 数据结构 (45分)"),
    ("co", "计算层 · 组成原理 (45分)"),
    ("mem", "存储层 · 计组×OS交界"),
    ("os", "资源层 · 操作系统 (35分)"),
    ("cn", "通信层 · 计算机网络 (25分)"),
]

DOCS: list[DocSpec] = [
    DocSpec("00_408系统贯通总控手册.md", "00-master", "00", "总控手册 · 16讲总纲与覆盖矩阵", "prep", "全局"),
    DocSpec("01_考纲零考与极少考高危盲区红宝书（2009-2025全量统计）.md", "01-blindspots", "01", "零考与极少考防爆红宝书", "prep", "全局"),
    DocSpec("02_408官方特殊口径_王道2027勘误与个人高频避坑总录.md", "02-pitfalls", "02", "官方口径·勘误·个人避坑", "prep", "全局"),
    DocSpec("03_考前速查_全科必背公式常数_协议端口与八大母题大题模板.md", "03-cheatsheet", "03", "48h公式·端口·大题模板", "prep", "全局"),
    DocSpec("L00_序章_408的系统全景与八条母题.md", "L00", "L00", "序章 · 系统全景与八大母题", "prep", "全局"),
    DocSpec("L01-P1_内存模型_顺序表_链表.md", "L01-P1", "L01-P1", "内存模型·顺序表·链表", "ds", "DS"),
    DocSpec("L01-P2_栈与队列.md", "L01-P2", "L01-P2", "栈与队列", "ds", "DS"),
    DocSpec("L01-P3_栈的应用.md", "L01-P3", "L01-P3", "栈的应用与卡特兰数", "ds", "DS"),
    DocSpec("L01-P4_多维数组_特殊矩阵与KMP.md", "L01-P4", "L01-P4", "数组·特殊矩阵·KMP", "ds", "DS"),
    DocSpec("L02-P1_二叉树性质_遍历确定性与线索化.md", "L02-P1", "L02-P1", "二叉树性质与线索化", "ds", "DS"),
    DocSpec("L02-P2_树与森林_哈夫曼树与并查集.md", "L02-P2", "L02-P2", "树森林·哈夫曼·并查集·堆", "ds", "DS"),
    DocSpec("L02-P3_图的存储结构与遍历深度拓扑.md", "L02-P3", "L02-P3", "图存储·BFS/DFS·拓扑", "ds", "DS"),
    DocSpec("L02-P4_图的四大经典应用.md", "L02-P4", "L02-P4", "MST·最短路·拓扑·关键路径", "ds", "DS"),
    DocSpec("L03-P1_线性查找_折半判定树与平衡检索树.md", "L03-P1", "L03-P1", "折半·BST·AVL·红黑树", "ds", "DS"),
    DocSpec("L03-P2_面向外存的B树与散列表.md", "L03-P2", "L03-P2", "B/B+树与散列表", "ds", "DS"),
    DocSpec("L03-P3_九大内部排序全景对决.md", "L03-P3", "L03-P3", "九大内部排序与堆应用", "ds", "DS"),
    DocSpec("L03-P4_面向海量外存的败者树与外部排序.md", "L03-P4", "L03-P4", "败者树与外部排序", "ds", "DS"),
    DocSpec("L04_有限位宽的世界_数的表示与运算.md", "L04", "L04", "数制·补码·乘除·IEEE754", "co", "CO"),
    DocSpec("L05_契约层_指令系统与机器级代码.md", "L05", "L05", "指令系统与机器级代码", "co", "CO"),
    DocSpec("L06_时间维度的并行_CPU与流水线.md", "L06", "L06", "CPU数据通路与指令流水线", "co", "CO"),
    DocSpec("L07_局部性变成速度_存储层次与Cache.md", "L07", "L07", "存储层次·Cache·TLB", "mem", "CO"),
    DocSpec("L08_虚拟地址的魔术_内存管理全链路.md", "L08", "L08", "虚存·多级页表·页面置换", "mem", "OS"),
    DocSpec("L09_并发的抽象_进程线程与调度.md", "L09", "L09", "进程·线程·CPU调度", "os", "OS"),
    DocSpec("L10_并发的正确性_同步互斥与死锁.md", "L10", "L10", "PV同步互斥与死锁", "os", "OS"),
    DocSpec("L11_持久化与设备_文件磁盘与IO.md", "L11", "L11", "文件·磁盘·IO与计组总线", "os", "OS"),
    DocSpec("L12_分层的代价_体系结构物理层链路层.md", "L12", "L12", "体系结构·物理层·链路层", "cn", "CN"),
    DocSpec("L13_全球寻址_网络层.md", "L13", "L13", "网络层·IP·路由·组播移动IP", "cn", "CN"),
    DocSpec("L14_端到端的可靠性_传输层.md", "L14", "L14", "传输层·UDP·TCP与拥塞控制", "cn", "CN"),
    DocSpec("L15_收网_应用层与408全科统合.md", "L15", "L15", "应用层与408全科统合", "cn", "CN"),
]

FILENAME_TO_SLUG = {d.filename: d.slug for d in DOCS}

STACK_LAYERS = [
    {
        "name": "应用层协议 (DNS / FTP / 邮件 / HTTP)",
        "tag": "CN 6",
        "subject": "计算机网络",
        "desc": "C/S 与 P2P 分发极值、DNS 递归迭代、FTP 双连接、SMTP/MIME/POP3/IMAP 与 HTTP RTT 精算。",
        "seam": "HTTP 流水线 + TCP 慢开始联动（2022·Q40）；DNS + TCP 握手 + HTTP 总 RTT（2020·Q40）；浏览器回车全栈闭环。",
        "links": [{"label": "L15 应用层与全科统合", "url": "L15.html"}, {"label": "03 熟知端口速查", "url": "03-cheatsheet.html"}],
    },
    {
        "name": "传输层 (UDP / TCP 状态机 / 拥塞控制)",
        "tag": "CN 5",
        "subject": "计算机网络",
        "desc": "进程间端到端通信、UDP 12B 伪首部、TCP 3 次握手/4 次挥手 11 状态机、零窗口死锁与拥塞控制四算法。",
        "seam": "SYN/FIN 序号消耗 + 接收缓存硬约束 min(cwnd, rwnd) + 慢开始按 ACK 涨 vs 拥塞避免按 RTT 涨。",
        "links": [{"label": "L14 传输层", "url": "L14.html"}, {"label": "01 TCP 零窗口盲区", "url": "01-blindspots.html"}],
    },
    {
        "name": "网络层 (IPv4 / CIDR / NAT / 路由 / 组播 / 移动IP)",
        "tag": "CN 4",
        "subject": "计算机网络",
        "desc": "尽力而为分组转发、MTU 分片除 8、子网划分与最长前缀匹配、ARP/DHCP/ICMP、RIP/OSPF/BGP-4。",
        "seam": "过路由器 IP 不变 MAC 逐跳变、NAT 改源 IP 重算校验和、IP 组播 32:1 MAC 映射、移动 IP 三角路由。",
        "links": [{"label": "L13 网络层", "url": "L13.html"}],
    },
    {
        "name": "物理层与数据链路层 (编码 / CRC / 滑动窗口 / CSMA/CD / 交换机)",
        "tag": "CN 2~3",
        "subject": "计算机网络",
        "desc": "奈氏/香农双极限、CRC 与海明纠错码、停等/GBN/SR 窗口上限、以太网最小帧 64B、802.1Q 与 802.11 四地址。",
        "seam": "交换机隔离冲突域不隔离广播域（自学习表只登记发送端源 MAC）；信道利用率与 RTT 联动。",
        "links": [{"label": "L12 体系结构·物理·链路层", "url": "L12.html"}],
    },
    {
        "name": "文件与 I/O 子系统 (inode / VFS / 磁盘调度 / DMA / 中断)",
        "tag": "OS 4~5 + CO 6",
        "subject": "OS × 计组交界",
        "desc": "两级打开文件表与 fd、Unix 13 项混合索引、VFS 与挂载、单双缓冲、SPOOLing、磁盘与 SSD、程序中断与 DMA 周期挪用。",
        "seam": "逻辑文件块号 → inode 多级索引 → 物理扇区寻道调度；外设数据 → DMA 周期挪用 → 主存与中断响应。",
        "links": [{"label": "L11 文件·磁盘·IO与总线", "url": "L11.html"}],
    },
    {
        "name": "并发、进程调度与 PV 同步互斥",
        "tag": "OS 1~2",
        "subject": "操作系统",
        "desc": "内核态/用户态与系统调用、进程七状态与 PCB、ULT/KLT、六大调度算法、软硬件互斥、PV 五大母题、死锁与银行家算法。",
        "seam": "trap 系统调用断点 vs 外中断断点；PV 先同步后互斥铁律；死锁资源分配图判环。",
        "links": [{"label": "L09 进程线程与调度", "url": "L09.html"}, {"label": "L10 同步互斥与死锁", "url": "L10.html"}],
    },
    {
        "name": "存储层次与虚拟内存 (TLB / 多级页表 / Cache / 置换)",
        "tag": "CO 3 + OS 3",
        "subject": "计组 × OS 第1大题户",
        "desc": "SRAM/DRAM 引脚复用、低位多体交叉、Cache 三大映射/写策略/AMAT、多级页表、段页式、VIPT 与五大页面置换算法。",
        "seam": "VA → TLB → 多级页表 → 缺页 Fault → PA → Cache Tag/Index/Offset 全链路一次贯通。",
        "links": [{"label": "L07 存储层次与Cache", "url": "L07.html"}, {"label": "L08 内存管理全链路", "url": "L08.html"}],
    },
    {
        "name": "指令系统、CPU 数据通路与数制运算器",
        "tag": "CO 1~2, 4~5",
        "subject": "组成原理",
        "desc": "CPU 性能公式、模 2ⁿ 补码与 OF/SF/ZF/CF、IEEE 754、扩展操作码与相对寻址、栈帧、硬布线/微程序与五段流水线冒险。",
        "seam": "ISA 契约到单总线微操作节拍；BEQ 在 MEM 改 PC 与 Load-Use 气泡；函数栈帧 EBP/ESP 与标志位联动。",
        "links": [{"label": "L04 数制与运算", "url": "L04.html"}, {"label": "L05 指令系统与栈帧", "url": "L05.html"}, {"label": "L06 CPU与流水线", "url": "L06.html"}],
    },
    {
        "name": "横向形状语言：数据结构 (线性表 / 树图 / 查找 / 排序)",
        "tag": "DS 45分",
        "subject": "横穿全栈 4 科",
        "desc": "顺序 vs 链式二分、栈/队列/KMP、树/哈夫曼/并查集/图、折半/AVL/红黑树/B+树/散列、九大内排与败者树外排。",
        "seam": "45 分 DS 是后面三科的词汇表：B+ 树对齐磁盘块、组相联=分桶、Trie=CIDR、图判环=死锁。",
        "links": [{"label": "L01-P1 线性表", "url": "L01-P1.html"}, {"label": "L02-P4 图应用", "url": "L02-P4.html"}, {"label": "L03-P1 检索树", "url": "L03-P1.html"}, {"label": "L03-P3 排序", "url": "L03-P3.html"}],
    },
]

MOTIFS = [
    {
        "id": "M1",
        "title": "抽象与分层",
        "anchor": "m1-%E6%8A%BD%E8%B1%A1%E4%B8%8E%E5%88%86%E5%B1%82",
        "core": "每层只承诺接口，隐藏实现；层内可任意替换，只要接口不变。",
        "ds": "ADT 逻辑结构与物理存储（顺序/链式）分离。",
        "co": "ISA 指令集契约 vs 底层微架构（单总线/多周期/乱序流水线）。",
        "os": "进程（CPU 抽象）、虚拟内存（主存抽象）、文件与 VFS（外存抽象）。",
        "cn": "OSI 7 层 / TCP/IP 4 层、Socket、MIME 屏蔽 SMTP 7 位 ASCII 限制。",
    },
    {
        "id": "M2",
        "title": "命名与间接",
        "anchor": "m2-%E5%91%BD%E5%90%8D%E4%B8%8E%E9%97%B4%E6%8E%A5",
        "core": "名字与物理位置间永远隔着一张表；表怎么查、查几级，决定系统多快。",
        "ds": "散列表映射、链表指针、索引分块表、比较树。",
        "co": "虚页号 → TLB / 多级页表 → 物理页框号 → Cache Tag 比对。",
        "os": "逻辑块 → 目录项 → inode → 间接盘块；进程 fd → 系统打开文件表。",
        "cn": "域名 → DNS → IP → 路由表(FIB) → ARP → MAC → 交换机自学习表。",
    },
    {
        "id": "M3",
        "title": "局部性",
        "anchor": "m3-%E5%B1%80%E9%83%A8%E6%80%A7",
        "core": "访问高度有偏 → 把“随机”改造成“顺序”，把“远”改造成“近”。",
        "ds": "B+ 树单结点对齐磁盘块、数组按行优先访问配合缓存行预取。",
        "co": "Cache 按整块调入（空间局部性）、TLB 缓存热点页表项（时间局部性）。",
        "os": "工作集防抖动、page cache 缓冲区、mmap 按需缺页。",
        "cn": "DNS / ARP 本地缓存(TTL)、HTTP 条件 GET(304) 与 keep-alive 连接复用。",
    },
    {
        "id": "M4",
        "title": "有序性",
        "anchor": "m4-%E6%9C%89%E5%BA%8F%E6%80%A7",
        "core": "只要有序或满足前缀互斥，一次比较就能排除一半候选或唯一解码。",
        "ds": "折半、BST/AVL/红黑树/B树、九大排序与外部归并、哈夫曼前缀码。",
        "co": "扩展操作码（同源前缀码防歧义）、结构体边界对齐、补码符号位单调保序。",
        "os": "磁盘电梯调度 SSTF/SCAN/C-SCAN、资源按序分配破坏死锁循环等待。",
        "cn": "CIDR 最长前缀匹配（LPM）、路由聚合、OSPF Dijkstra 有序松弛。",
    },
    {
        "id": "M5",
        "title": "容量有限与替换",
        "anchor": "m5-%E5%AE%B9%E9%87%8F%E6%9C%89%E9%99%90%E4%B8%8E%E6%9B%BF%E6%8D%A2",
        "core": "空间装不下就必须选丢谁；所有替换算法都在用不同姿势猜未来。",
        "ds": "散列冲突开放定址/拉链、置换-选择排序工作区冻结淘汰。",
        "co": "Cache / TLB 替换（LRU / FIFO / 随机）、定长整数与浮点舍入。",
        "os": "页面置换（OPT / FIFO Belady 异常 / LRU / 改进型 CLOCK）、动态分区 FF/BF/WF。",
        "cn": "ARP 表与交换机 MAC 表 TTL 老化淘汰、路由器输出队列满丢包。",
    },
    {
        "id": "M6",
        "title": "并发与互斥",
        "anchor": "m6-%E5%B9%B6%E5%8F%91%E4%B8%8E%E4%BA%92%E6%96%A5",
        "core": "多执行流共享有限资源，只会出竞争（互斥）与先后（同步）两类问题。",
        "ds": "资源分配图判环（拓扑排序无法消尽即死锁）、AOE 关键路径并行。",
        "co": "流水线三大冒险（结构/RAW 数据/控制）、旁路与气泡、多重中断屏蔽字。",
        "os": "临界区四准则、Peterson/TSL/Swap、PV 信号量先同步后互斥、管程、银行家。",
        "cn": "CSMA/CD 争用期退避、CSMA/CA、令牌传递、TCP 滑动窗口并发发送与序号同步。",
    },
    {
        "id": "M7",
        "title": "冗余与可靠性",
        "anchor": "m7-%E5%86%97%E4%BD%99%E4%B8%8E%E5%8F%AF%E9%9D%A0%E6%80%A7",
        "core": "用额外空间/时间带宽换取检错、纠错与状态可恢复性，且代价精确可算。",
        "ds": "循环队列牺牲一单元判满、双向链表前后指针、线索二叉树 tag。",
        "co": "奇偶校验、双符号位变形补码判溢、异步总线全互锁应答。",
        "os": "文件系统超级块备份、页表 R/W/X 权限位与用户/内核硬件双模式隔离。",
        "cn": "CRC 模 2 除、海明码码距、UDP/TCP 12B 伪首部校验和、ARQ 重传与 2MSL。",
    },
    {
        "id": "M8",
        "title": "量化与守恒",
        "anchor": "m8-%E9%87%8F%E5%8C%96%E4%B8%8E%E5%AE%88%E6%81%92",
        "core": "一切性能都能写成 总代价 = Σ(次数 × 单次代价)，优化必先抓最大项。",
        "ds": "渐近复杂度、ASL、比较排序下界 Ω(n log n)、最佳归并树 WPL。",
        "co": "CPU 时间 = N×CPI×τ、AMAT = h·tc + (1-h)·tm、流水线加速比与吞吐率。",
        "os": "调度周转/带权周转、EAT 有效访存、磁盘寻道+旋转+传输总时间。",
        "cn": "奈氏/香农极值、信道利用率、最小帧长 2τC、HTTP RTT 与 TCP cwnd 演进。",
    },
]

Q_PILL_RE = re.compile(r"^(20(?:09|1[0-9]|2[0-6]))[·.]Q(\d{2})(?:\((\d+)\))?$")
Q_INLINE_RE = re.compile(r"(20(?:09|1[0-9]|2[0-6]))[·.]Q(\d{2}(?:\(\d+\))?)")


def copy_static_assets() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if KATEX_DST.exists():
        shutil.rmtree(KATEX_DST)
    shutil.copytree(KATEX_SRC, KATEX_DST)

    if IMAGES_DST.exists():
        shutil.rmtree(IMAGES_DST)
    IMAGES_DST.mkdir(parents=True, exist_ok=True)
    for item in IMAGES_SRC.iterdir():
        if item.is_file() and item.suffix.lower() in {".svg", ".png", ".jpg", ".jpeg", ".webp"}:
            shutil.copy2(item, IMAGES_DST / item.name)

    if MISTAKE_IMGS_DST.exists():
        shutil.rmtree(MISTAKE_IMGS_DST)
    if MISTAKE_IMGS_SRC.exists():
        shutil.copytree(MISTAKE_IMGS_SRC, MISTAKE_IMGS_DST)


def detect_svg_bg(img_rel: str) -> str:
    name = pathlib.Path(img_rel).name
    p = IMAGES_SRC / name
    if not p.exists() or p.suffix.lower() != ".svg":
        return "light"
    head = p.read_text(encoding="utf-8", errors="ignore")[:1500]
    return "dark" if ("#0f172a" in head or "#1e293b" in head or "bgGrad" in head) else "light"


def rewrite_internal_links(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        decoded = urllib.parse.unquote(target)
        # Check if pointing inside 408大纲系统贯通
        m_file = re.search(r"408大纲系统贯通[/\\]([^/#\)]+\.md)(#[^\)]*)?$", decoded, re.IGNORECASE)
        if m_file:
            fname = m_file.group(1)
            frag = m_file.group(2) or ""
            if fname in FILENAME_TO_SLUG:
                return f"[{label}]({FILENAME_TO_SLUG[fname]}.html{frag})"
        # Check relative .md links inside same folder (with optional #fragment)
        decoded_no_frag, _, frag2 = decoded.partition("#")
        frag_suffix = f"#{frag2}" if frag2 else ""
        for fname, slug in FILENAME_TO_SLUG.items():
            if decoded_no_frag == fname or decoded_no_frag.endswith("/" + fname):
                return f"[{label}]({slug}.html{frag_suffix})"
        if target.startswith("../"):
            return f"[{label}](../{target})"
        return m.group(0)

    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", repl, text)


def fix_tex_for_katex(tex: str) -> str:
    # Repair legacy control-character escapes in imported mistake notes (e.g., \approx / \frac / \times / \text)
    tex = tex.replace("\x07", r"\a").replace("\x0c", r"\f").replace("\x08", r"\b")
    tex = re.sub(r"(?:(?<=^)|(?<=[^a-zA-Z\\]))ext\{", r"\\text{", tex)
    tex = re.sub(r"\nrac\{", r"\\frac{", tex)
    tex = re.sub(r"\trac\{", r"\\frac{", tex)

    # Fix \text{...·...} where U+00B7 triggers undefined \cdotp in KaTeX text mode
    def fix_text_group(m: re.Match[str]) -> str:
        inner = m.group(1)
        if "·" in inner:
            inner = inner.replace("·", r"}\cdot\text{")
        return r"\text{" + inner + "}"

    return re.sub(r"\\text\{([^{}]*)\}", fix_text_group, tex)


def fix_mermaid_src(code: str) -> str:
    # In sequenceDiagram, raw ';' inside message labels splits parser statements
    if code.lstrip().startswith("sequenceDiagram"):
        out_lines = []
        for ln in code.splitlines():
            if ";" in ln and not ln.strip().startswith("%%"):
                ln = ln.replace(";", "；")
            out_lines.append(ln)
        return "\n".join(out_lines)
    return code


def extract_math_and_mermaid(md_text: str) -> tuple[str, list[dict[str, Any]], list[dict[str, str]]]:
    """Protect $$...$$ and $...$ outside code fences/inline code with opaque tokens."""
    lines = md_text.splitlines(keepends=True)
    out: list[str] = []
    math_items: list[dict[str, Any]] = []
    mermaid_items: list[dict[str, str]] = []

    in_fence = False
    fence_char = ""
    fence_len = 0
    in_display_math = False
    dm_buf: list[str] = []
    dm_prefix = ""

    for ln in lines:
        # Detect fenced code block toggle (also handles quoted fences like > ```c)
        m_unq = re.match(r"^(\s*(?:>\s*)*)(.*)$", ln, re.DOTALL)
        prefix = m_unq.group(1) if m_unq else ""
        body = m_unq.group(2) if m_unq else ln

        if not in_display_math:
            fm = re.match(r"^(`{3,}|~{3,})(.*)$", body.rstrip("\r\n"))
            if not in_fence and fm:
                in_fence = True
                fence_char = fm.group(1)[0]
                fence_len = len(fm.group(1))
                out.append(ln)
                continue
            elif in_fence and re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", body.rstrip("\r\n")):
                in_fence = False
                out.append(ln)
                continue

        if in_fence:
            out.append(ln)
            continue

        # Handle multi-line $$...$$ blocks (even inside > blockquotes)
        if in_display_math:
            stripped_body = body
            if "$$" in stripped_body:
                before, after = stripped_body.split("$$", 1)
                dm_buf.append(before)
                tex = "".join(dm_buf).strip()
                idx = len(math_items)
                math_items.append({"display": True, "tex": fix_tex_for_katex(tex)})
                in_display_math = False
                # Emit token with original opening blockquote prefix
                trailing = process_inline_line(after, math_items)
                out.append(f"{dm_prefix}@@MATH_{idx}@@{trailing}")
                dm_buf = []
                dm_prefix = ""
            else:
                dm_buf.append(stripped_body)
            continue

        # Check if a multi-line $$ starts on this line without closing on same line
        # First mask inline code spans so $$ inside `...` isn't treated as math
        temp_no_code = re.sub(r"`[^`\n]+`", lambda m: " " * len(m.group(0)), body)
        dd_positions = [m.start() for m in re.finditer(r"\$\$", temp_no_code)]
        if len(dd_positions) % 2 == 1:
            last_pos = dd_positions[-1]
            before_part = body[:last_pos]
            after_open = body[last_pos + 2 :]
            before_done = process_inline_line(before_part, math_items)
            dm_prefix = prefix
            if before_done.strip():
                out.append(f"{prefix}{before_done}\n")
            in_display_math = True
            dm_buf = [after_open]
            continue

        # Normal single-line processing
        out.append(prefix + process_inline_line(body, math_items))

    return "".join(out), math_items, mermaid_items


def process_inline_line(line: str, math_items: list[dict[str, Any]]) -> str:
    """Replace $$...$$ and $...$ on a single line while preserving `inline code`."""
    res: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        # Skip inline code spans `...` (multi-backtick aware)
        if ch == "`":
            tick_len = 1
            while i + tick_len < n and line[i + tick_len] == "`":
                tick_len += 1
            close_idx = line.find("`" * tick_len, i + tick_len)
            if close_idx != -1:
                res.append(line[i : close_idx + tick_len])
                i = close_idx + tick_len
                continue
            res.append(line[i : i + tick_len])
            i += tick_len
            continue

        # Escaped \$
        if ch == "\\" and i + 1 < n and line[i + 1] == "$":
            res.append(r"\$")
            i += 2
            continue

        # Single-line $$...$$
        if ch == "$" and i + 1 < n and line[i + 1] == "$":
            close_idx = line.find("$$", i + 2)
            if close_idx != -1:
                tex = line[i + 2 : close_idx].strip()
                idx = len(math_items)
                math_items.append({"display": True, "tex": fix_tex_for_katex(tex)})
                res.append(f"@@MATH_{idx}@@")
                i = close_idx + 2
                continue

        # Inline $...$
        if ch == "$":
            # Find matching unescaped $
            j = i + 1
            found = -1
            while j < n:
                if line[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if line[j] == "$":
                    found = j
                    break
                if line[j] == "\n":
                    break
                j += 1
            if found != -1 and found > i + 1:
                tex = line[i + 1 : found].strip()
                idx = len(math_items)
                math_items.append({"display": False, "tex": fix_tex_for_katex(tex)})
                res.append(f"@@MATH_{idx}@@")
                i = found + 1
                continue

        res.append(ch)
        i += 1
    joined = "".join(res)
    return fix_cjk_bold_line(joined)


def fix_cjk_bold_line(line: str) -> str:
    """Convert **bold** spans adjacent to CJK punctuation into <strong>...</strong> while preserving inline code."""
    if "**" not in line:
        return line
    ics: list[str] = []

    def hide_ic(m: re.Match[str]) -> str:
        idx = len(ics)
        ics.append(m.group(0))
        return f"@@IC_{idx}@@"

    masked = re.sub(r"(`+)([^`\n]+?)\1", hide_ic, line)
    masked = re.sub(
        r"(?<!\*)\*\*(?!\s)((?:(?!\*\*).)+?)(?<!\s)\*\*(?!\*)",
        r"<strong>\1</strong>",
        masked,
    )
    return re.sub(r"@@IC_(\d+)@@", lambda m: ics[int(m.group(1))], masked)


def render_all_katex(all_math: list[dict[str, Any]]) -> list[str]:
    """Batch-render all KaTeX expressions in one fast Node invocation."""
    SCRATCH_DIR.mkdir(exist_ok=True)
    in_path = SCRATCH_DIR / "_katex_in.json"
    out_path = SCRATCH_DIR / "_katex_out.json"
    in_path.write_text(json.dumps(all_math, ensure_ascii=False), encoding="utf-8")

    node_script = f"""
const fs = require('fs');
const katex = require({json.dumps(str(KATEX_JS))});
const items = JSON.parse(fs.readFileSync({json.dumps(str(in_path))}, 'utf8'));
const out = items.map(it => {{
  try {{
    const html = katex.renderToString(it.tex, {{
      displayMode: !!it.display,
      throwOnError: true,
      strict: false
    }});
    return it.display ? `<div class="math-display">${{html}}</div>` : `<span class="math-inline">${{html}}</span>`;
  }} catch (e) {{
    throw new Error('KaTeX failed for ' + JSON.stringify(it.tex) + ': ' + e.message);
  }}
}});
fs.writeFileSync({json.dumps(str(out_path))}, JSON.stringify(out), 'utf8');
"""
    subprocess.run(["node", "-e", node_script], check=True)
    rendered = json.loads(out_path.read_text(encoding="utf-8"))
    in_path.unlink(missing_ok=True)
    out_path.unlink(missing_ok=True)
    return rendered


def render_all_mermaid(all_mmd: list[str]) -> list[dict[str, str]]:
    """Batch-render all Mermaid diagrams in Light and Dark themes via Playwright Chromium."""
    if not all_mmd:
        return []
    if MERMAID_RUNTIME is None or not MERMAID_RUNTIME.exists():
        print("  [INFO] MERMAID_RUNTIME not set; rendering Mermaid blocks as styled source blocks.")
        return [{"light": f"<pre class='mermaid-fallback'>{html.escape(c)}</pre>", "dark": f"<pre class='mermaid-fallback'>{html.escape(c)}</pre>", "src": c} for c in all_mmd]
    from playwright.sync_api import sync_playwright

    mmd_js = MERMAID_RUNTIME.read_text(encoding="utf-8")
    results: list[dict[str, str]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.route(
            "http://mmd.local/mermaid.js",
            lambda route: route.fulfill(status=200, content_type="application/javascript", body=mmd_js),
        )
        page.route(
            "http://mmd.local/index.html",
            lambda route: route.fulfill(
                status=200,
                content_type="text/html",
                body="""<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<script type="module">
  import mermaid from '/mermaid.js';
  window.__renderPair = async (idx, code) => {
    mermaid.initialize({ startOnLoad: false, securityLevel: 'loose', theme: 'default', flowchart: { useMaxWidth: true, htmlLabels: true } });
    const light = await mermaid.render('mmd-l-' + idx, code);
    mermaid.initialize({ startOnLoad: false, securityLevel: 'loose', theme: 'dark', flowchart: { useMaxWidth: true, htmlLabels: true } });
    const dark = await mermaid.render('mmd-d-' + idx, code);
    return { light: light.svg, dark: dark.svg };
  };
  window.__mmdReady = true;
</script></body></html>""",
            ),
        )
        page.goto("http://mmd.local/index.html")
        page.wait_for_function("window.__mmdReady === true")

        for idx, code in enumerate(all_mmd):
            res = page.evaluate("([i, c]) => window.__renderPair(i, c)", [idx, code])
            results.append({"light": res["light"], "dark": res["dark"], "src": code})
        browser.close()
    return results


def create_markdown_renderer(mmd_collector: list[str]) -> markdown_it.MarkdownIt:
    def highlight_code(code: str, lang: str, _attrs: str) -> str:
        lang_clean = (lang or "").strip().lower()
        if lang_clean == "mermaid":
            fixed = fix_mermaid_src(code.strip())
            idx = len(mmd_collector)
            mmd_collector.append(fixed)
            return f'<div class="mermaid-placeholder" data-mmd-idx="{idx}"></div>'

        lexer_map = {
            "c": "c",
            "cpp": "cpp",
            "c++": "cpp",
            "bash": "bash",
            "sh": "bash",
            "assembly": "nasm",
            "asm": "nasm",
            "text": "text",
            "": "text",
        }
        lex_name = lexer_map.get(lang_clean, lang_clean)
        try:
            lexer = get_lexer_by_name(lex_name, stripall=False)
        except Exception:
            lexer = TextLexer()

        formatter = HtmlFormatter(nowrap=True, classprefix="tok-")
        highlighted = pygments_highlight(code, lexer, formatter)
        label = lang_clean.upper() if lang_clean else "TEXT"
        return (
            f'<div class="code-card">'
            f'<div class="code-card-head"><span>{html.escape(label)}</span>'
            f'<button type="button" class="copy-btn">复制</button></div>'
            f'<pre><code>{highlighted}</code></pre>'
            f'</div>'
        )

    md = (
        markdown_it.MarkdownIt("commonmark", {"html": True, "typographer": False, "highlight": highlight_code})
        .enable("table")
        .enable("strikethrough")
    )

    # Override fence rule so highlighted output isn't wrapped in extra <pre><code>
    def fence_rule(_self, tokens, idx, options, env):
        token = tokens[idx]
        info = token.info.strip() if token.info else ""
        lang = info.split()[0] if info else ""
        return highlight_code(token.content, lang, "")

    md.add_render_rule("fence", fence_rule)
    return md


def clean_dom_text(node: Tag | None) -> str:
    """Extract readable plain text from BeautifulSoup node without KaTeX MathML duplication."""
    if node is None:
        return ""
    clone = BeautifulSoup(str(node), "html.parser")
    for junk in clone.select(".katex-mathml, annotation, .recall-peek-btn, .bm-btn, .copy-btn"):
        junk.decompose()
    return re.sub(r"\s+", " ", clone.get_text(" ", strip=True)).strip()


def clean_mistake_radar_summary(full_txt: str) -> str:
    """Prioritize showing the actual 🔥 个人实考踩坑 takeaway rather than cutting off mid-stem."""
    idx = full_txt.find("🔥")
    if idx != -1 and idx > 28:
        focus = full_txt[idx:].strip()
        prefix = full_txt[: min(idx, 36)].strip(" ·|-")
        combined = f"{prefix}｜{focus}" if prefix else focus
        return combined[:190] + ("…" if len(combined) > 190 else "")
    return full_txt[:190] + ("…" if len(full_txt) > 190 else "")


def make_recall_cloak(soup: BeautifulSoup, nodes: list[Any], block_mode: bool = False) -> Tag:
    tag_name = "div" if block_mode else "span"
    wrapper = soup.new_tag(tag_name, attrs={"class": "recall-cloak", "data-recall-cell": "true"})
    content = soup.new_tag(tag_name, attrs={"class": "recall-content"})
    for nd in nodes:
        content.append(nd)
    btn = soup.new_tag("button", attrs={"type": "button", "class": "recall-peek-btn"})
    btn.string = "👁️ 点击揭晓"
    wrapper.append(content)
    wrapper.append(btn)
    return wrapper


def postprocess_html(
    raw_html: str,
    doc: DocSpec,
    math_html_list: list[str],
    mmd_rendered: list[dict[str, str]],
    search_index: list[dict[str, Any]],
    mistakes_index: list[dict[str, Any]],
) -> dict[str, Any]:
    """Post-process HTML AST: math/mermaid injection, callouts, recall cloaks, anchors, search index."""
    # 1. Restore pre-rendered KaTeX tokens before BeautifulSoup parsing
    def repl_math(m: re.Match[str]) -> str:
        idx = int(m.group(1))
        return math_html_list[idx]

    html_with_math = re.sub(r"@@MATH_(\d+)@@", repl_math, raw_html)
    soup = BeautifulSoup(html_with_math, "html.parser")

    # 2. Replace Mermaid placeholders
    for ph in soup.select(".mermaid-placeholder"):
        idx = int(ph["data-mmd-idx"])
        mmd = mmd_rendered[idx]
        card = soup.new_tag("div", attrs={"class": "mermaid-card"})
        bar = soup.new_tag("div", attrs={"class": "diagram-bar"})
        title = soup.new_tag("span", attrs={"class": "diagram-bar-title"})
        title.string = "📊 逻辑流程图 (Mermaid)"
        acts = soup.new_tag("div", attrs={"class": "diagram-actions"})
        b_src = soup.new_tag("button", attrs={"type": "button", "class": "icon-btn js-toggle-mmd-src"})
        b_src.string = "</> 源码"
        b_zoom = soup.new_tag("button", attrs={"type": "button", "class": "icon-btn js-zoom-mmd"})
        b_zoom.string = "🔍 全屏缩放"
        acts.extend([b_src, b_zoom])
        bar.extend([title, acts])

        render_div = soup.new_tag("div", attrs={"class": "mermaid-render"})
        l_wrap = BeautifulSoup(f'<div class="mmd-svg-light">{mmd["light"]}</div>', "html.parser")
        d_wrap = BeautifulSoup(f'<div class="mmd-svg-dark">{mmd["dark"]}</div>', "html.parser")
        render_div.append(l_wrap)
        render_div.append(d_wrap)

        src_wrap = soup.new_tag("div", attrs={"class": "mermaid-src-wrap"})
        pre = soup.new_tag("pre")
        pre.string = mmd["src"]
        src_wrap.append(pre)

        card.extend([bar, render_div, src_wrap])
        ph.replace_with(card)

    # 3. Upgrade GFM Alert blockquotes
    alert_meta = {
        "CAUTION": ("caution", "🚨 考纲零考高危警报 · 盲区必防"),
        "WARNING": ("warning", "⚠️ 极少考 / 高危切面预警"),
        "IMPORTANT": ("important", "📌 考场核心铁律"),
        "TIP": ("tip", "💡 推导与手算示范"),
        "NOTE": ("note", "📝 基础补充说明"),
    }
    for bq in list(soup.find_all("blockquote")):
        first_p = bq.find("p", recursive=False)
        if not first_p:
            continue
        txt = first_p.get_text()
        m_alert = re.match(r"^\s*\[!(CAUTION|WARNING|IMPORTANT|TIP|NOTE)\]\s*", txt)
        if not m_alert:
            continue
        kind = m_alert.group(1)
        cls_suffix, hdr_label = alert_meta[kind]
        # Strip [!TYPE] from first text node inside first_p
        for child in list(first_p.contents):
            if isinstance(child, NavigableString):
                new_s = re.sub(r"^\s*\[!(CAUTION|WARNING|IMPORTANT|TIP|NOTE)\]\s*", "", str(child))
                child.replace_with(NavigableString(new_s))
                break
        # Strip leading <br> or empty whitespace if first_p starts with <br>
        while first_p.contents and (
            (isinstance(first_p.contents[0], NavigableString) and not str(first_p.contents[0]).strip())
            or (isinstance(first_p.contents[0], Tag) and first_p.contents[0].name == "br")
        ):
            first_p.contents[0].extract()
        if not first_p.get_text(strip=True) and not first_p.find():
            first_p.decompose()

        callout = soup.new_tag("div", attrs={"class": f"callout callout-{cls_suffix}"})
        if kind in {"CAUTION", "WARNING"}:
            callout["data-study-tag"] = "blindspot"
        hdr = soup.new_tag("div", attrs={"class": "callout-header"})
        hdr.string = hdr_label
        callout.append(hdr)
        for child in list(bq.contents):
            callout.append(child)
        bq.replace_with(callout)

    # 4. Upgrade custom SVG / PNG images into interactive Figure Cards
    for img in list(soup.find_all("img")):
        src = img.get("src", "")
        alt = img.get("alt", "全景架构图")
        if src.startswith("images/"):
            new_src = "assets/" + src
            bg_kind = detect_svg_bg(src)
        else:
            new_src = src
            bg_kind = "light"
        img["src"] = new_src

        parent_p = img.parent if img.parent and img.parent.name == "p" and len(img.parent.contents) == 1 else None
        fig = soup.new_tag("figure", attrs={"class": "diagram-figure"})
        bar = soup.new_tag("div", attrs={"class": "diagram-bar"})
        btitle = soup.new_tag("span", attrs={"class": "diagram-bar-title"})
        btitle.string = f"🖼️ {alt}"
        bact = soup.new_tag("div", attrs={"class": "diagram-actions"})
        zbtn = soup.new_tag("button", attrs={"type": "button", "class": "icon-btn js-zoom-fig"})
        zbtn.string = "🔍 放大 / 拖拽缩放"
        bact.append(zbtn)
        bar.extend([btitle, bact])

        stage = soup.new_tag("div", attrs={"class": f"diagram-stage svg-{bg_kind}-bg"})
        if parent_p:
            parent_p.replace_with(fig)
        else:
            img.replace_with(fig)
        stage.append(img)
        fig.extend([bar, stage])

        # Absorb immediately following "图注：" blockquote if present
        nxt = fig.find_next_sibling()
        if nxt and nxt.name == "blockquote" and "图注" in nxt.get_text():
            cap = soup.new_tag("figcaption", attrs={"class": "diagram-caption"})
            for c in list(nxt.contents):
                cap.append(c)
            fig.append(cap)
            nxt.decompose()

    # 5. Upgrade Truth-Question Pills & Mistake Badges
    for code_el in list(soup.find_all("code")):
        if code_el.find_parent("pre"):
            continue
        t = code_el.get_text(strip=True)
        mq = Q_PILL_RE.match(t)
        if mq:
            qid = f"{mq.group(1)}-Q{mq.group(2)}"
            pill = soup.new_tag("span", attrs={"class": "q-pill", "data-qid": qid})
            pill.string = t
            code_el.replace_with(pill)

    # Highlight 🔥【个人实考踩坑】 text markers
    for strong in list(soup.find_all("strong")):
        if strong.find_parent("pre"):
            continue
        st = strong.get_text(strip=True)
        if "个人实考踩坑" in st and len(st) <= 20:
            badge = soup.new_tag("span", attrs={"class": "mistake-badge"})
            badge.string = "🔥 个人实考踩坑"
            strong.replace_with(badge)

    # 6. Process Headings -> Anchors, TOC, Bookmarks
    toc_items: list[dict[str, Any]] = []
    h_counter = 0
    used_ids: set[str] = set()
    for h in soup.find_all(["h1", "h2", "h3", "h4"]):
        if h.find_parent(class_="callout"):
            continue
        txt = clean_dom_text(h)
        if h.name == "h1":
            h_id = "top"
            h["id"] = h_id
            continue
        h_counter += 1
        # Slugify preserving CJK + ASCII
        slug_part = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", txt.lower()).strip("-")
        h_id = f"sec-{h_counter}" if not slug_part else f"{slug_part[:42]}"
        if h_id in used_ids:
            h_id = f"{h_id}-{h_counter}"
        used_ids.add(h_id)
        h["id"] = h_id

        if h.name in {"h2", "h3"}:
            lv = 2 if h.name == "h2" else 3
            toc_items.append({"id": h_id, "text": txt, "level": lv})
            # Wrap heading inner content + add bookmark button
            inner_span = soup.new_tag("span", attrs={"class": "heading-text"})
            for c in list(h.contents):
                inner_span.append(c)
            tools = soup.new_tag("span", attrs={"class": "heading-tools"})
            bm = soup.new_tag(
                "button",
                attrs={
                    "type": "button",
                    "class": "bm-btn",
                    "data-bm-url": f"{doc.slug}.html#{h_id}",
                    "data-bm-title": txt,
                    "data-bm-doc": f"{doc.badge} · {doc.short_title}",
                },
            )
            bm.string = "☆ 收藏"
            tools.append(bm)
            h.append(inner_span)
            h.append(tools)

            search_index.append(
                {
                    "type": "heading",
                    "slug": doc.slug,
                    "badge": doc.badge,
                    "docTitle": doc.short_title,
                    "title": txt,
                    "url": f"{doc.slug}.html#{h_id}",
                    "snippet": f"{doc.badge} {doc.short_title} › {txt}",
                }
            )

    # 7. Tables: Wrap in .table-wrap, Index Truth Questions & Mistakes, Add Active Recall Cloak
    row_counter = 0
    for tbl in list(soup.find_all("table")):
        wrap = soup.new_tag("div", attrs={"class": "table-wrap"})
        tbl.replace_with(wrap)
        wrap.append(tbl)

        headers = [th.get_text(" ", strip=True) for th in tbl.select("thead th")]
        is_truth_tbl = any("题号" in h for h in headers)
        # Decide which column indices can be masked in Active Recall mode
        recall_cols: set[int] = set()
        if headers:
            if is_truth_tbl:
                recall_cols.add(len(headers) - 1)
            for idx, h in enumerate(headers):
                if any(
                    kw in h
                    for kw in (
                        "官口径",
                        "官方勘误",
                        "防爆钩子",
                        "核心公式",
                        "易错提醒",
                        "最小总耗时",
                        "处理方式",
                        "四科中的",
                        "一句秒杀",
                    )
                ):
                    recall_cols.add(idx)

        for tr in tbl.select("tbody tr"):
            tds = tr.find_all("td", recursive=False)
            if not tds:
                continue
            row_txt = tr.get_text(" ", strip=True)
            has_mistake = "个人实考踩坑" in row_txt or "🔥" in row_txt
            if has_mistake:
                tr["data-has-mistake"] = "true"

            # Assign row anchor and index truth questions + mistakes
            pills = tr.select(".q-pill")
            if is_truth_tbl or has_mistake:
                row_counter += 1
                if pills:
                    qid_text = pills[0].get_text(strip=True)
                    rid = f"q-{doc.slug}-{re.sub(r'[^0-9A-Za-z]+', '-', qid_text)}-{row_counter}"
                else:
                    qid_text = ""
                    rid = f"row-{doc.slug}-{row_counter}"
                tr["id"] = rid

                if is_truth_tbl and pills:
                    topic = clean_dom_text(tds[-2]) if len(tds) >= 2 else clean_dom_text(tr)
                    ans = clean_dom_text(tds[-1]) if len(tds) >= 1 else ""
                    search_index.append(
                        {
                            "type": "question",
                            "qid": qid_text,
                            "slug": doc.slug,
                            "badge": doc.badge,
                            "docTitle": doc.short_title,
                            "title": f"{qid_text} · {topic[:48]}",
                            "url": f"{doc.slug}.html#{rid}",
                            "snippet": ans[:160],
                        }
                    )
                if has_mistake and "个人实考踩坑" in row_txt and not doc.slug.startswith("00"):
                    clean_sum = clean_dom_text(tr)
                    summary_txt = clean_mistake_radar_summary(clean_sum)
                    mistakes_index.append(
                        {
                            "subject": doc.subject,
                            "badge": doc.badge,
                            "qid": qid_text or doc.badge,
                            "url": f"{doc.slug}.html#{rid}",
                            "summary": summary_txt,
                        }
                    )
                    search_index.append(
                        {
                            "type": "mistake",
                            "qid": qid_text or doc.badge,
                            "slug": doc.slug,
                            "badge": doc.badge,
                            "docTitle": doc.short_title,
                            "title": f"🔥 {qid_text or doc.badge} 个人实考踩坑",
                            "url": f"{doc.slug}.html#{rid}",
                            "snippet": summary_txt[:170],
                        }
                    )

            # Wrap recall-maskable table cells
            for col_idx in recall_cols:
                if 0 <= col_idx < len(tds):
                    td = tds[col_idx]
                    # Skip if empty or already wrapped
                    if td.get_text(strip=True) in {"", "—", "-"}:
                        continue
                    cloak = make_recall_cloak(soup, list(td.contents), block_mode=True)
                    td.append(cloak)

    # 8. Wrap inline Teacher Q&A Answers ("老师自问自答" / "老师自答" / "答：")
    qa_marker_re = re.compile(r"^(?:【)?(?:老师自问自答|老师自答|参考答案|答)(?:】)?[：:]?$")
    for container in list(soup.find_all(["p", "li"])):
        if container.find_parent("table") or container.find_parent("pre"):
            continue
        markers = [el for el in container.find_all(["strong", "em"], recursive=False) if qa_marker_re.match(el.get_text(strip=True))]
        if not markers:
            continue
        marker = markers[0]
        # Collect sibling nodes after marker (up to nested ul/ol)
        after_nodes: list[Any] = []
        cur = marker.next_sibling
        while cur is not None:
            nxt = cur.next_sibling
            if isinstance(cur, Tag) and cur.name in {"ul", "ol"}:
                break
            after_nodes.append(cur)
            cur = nxt

        # Check if after_nodes only has ':' / whitespace (meaning answer is in next sibling <p>/<ul> of parent!)
        meaningful_text = "".join(
            n.get_text() if isinstance(n, Tag) else str(n) for n in after_nodes
        ).lstrip("：: \n\t")

        if meaningful_text:
            # Strip leading '：' from first NavigableString
            if after_nodes and isinstance(after_nodes[0], NavigableString):
                s0 = re.sub(r"^[：:\s]+", "", str(after_nodes[0]))
                after_nodes[0] = NavigableString(s0)
            for n in list(container.contents):
                if n in after_nodes:
                    n.extract()
            # Keep a clean colon right after marker
            marker.insert_after(NavigableString("："))
            cloak = make_recall_cloak(soup, after_nodes, block_mode=False)
            marker.next_sibling.insert_after(cloak)
        else:
            # Answer lives in the next sibling block (e.g., <ul> after <p><strong>老师自问自答</strong>：</p>)
            sib = container.find_next_sibling()
            if sib and sib.name in {"ul", "ol", "p"}:
                cloak = make_recall_cloak(soup, [sib.extract()], block_mode=True)
                container.insert_after(cloak)

    # 9. Extract non-table personal mistakes inside prose/lists (only if not already captured)
    for el in list(soup.find_all(["p", "li"])):
        if el.find_parent("table") or el.find_parent("pre"):
            continue
        if el.find(class_="mistake-badge") and not doc.slug.startswith("00"):
            el["data-study-tag"] = "mistake"
            prev_h = el.find_previous(["h2", "h3", "h4"])
            anchor = prev_h.get("id", "") if prev_h else ""
            if not anchor or anchor == "top":
                anchor = f"pitfall-{doc.slug}-{len(mistakes_index) + 1}"
                el["id"] = anchor
            txt = clean_dom_text(el)
            mq = Q_INLINE_RE.search(txt)
            qid = f"{mq.group(1)}·Q{mq.group(2)}" if mq else doc.badge
            summary_txt = clean_mistake_radar_summary(txt)
            if not any(m["url"].startswith(f"{doc.slug}.html#") and m["qid"] == qid and m["summary"][:30] == summary_txt[:30] for m in mistakes_index):
                mistakes_index.append(
                    {
                        "subject": doc.subject,
                        "badge": doc.badge,
                        "qid": qid,
                        "url": f"{doc.slug}.html#{anchor}",
                        "summary": summary_txt,
                    }
                )

    # Calculate reading stats
    plain_text = soup.get_text(" ", strip=True)
    char_count = len(re.sub(r"\s+", "", plain_text))
    est_mins = max(3, round(char_count / 450))
    caution_cnt = len(soup.select(".callout-caution"))
    warning_cnt = len(soup.select(".callout-warning"))
    mistake_cnt = len(soup.select('[data-has-mistake="true"], [data-study-tag="mistake"]'))

    # Add doc-level entry to search index
    h1_el = soup.find("h1")
    h1_txt = h1_el.get_text(" ", strip=True) if h1_el else doc.short_title
    search_index.insert(
        0,
        {
            "type": "doc",
            "slug": doc.slug,
            "badge": doc.badge,
            "docTitle": doc.short_title,
            "title": h1_txt,
            "url": f"{doc.slug}.html",
            "snippet": f"约 {char_count} 字 · 预计 {est_mins} 分钟 · 零考警报 {caution_cnt} · 极少考 {warning_cnt}",
        },
    )

    return {
        "html": str(soup),
        "h1": h1_txt,
        "toc": toc_items,
        "char_count": char_count,
        "est_mins": est_mins,
        "caution_cnt": caution_cnt,
        "warning_cnt": warning_cnt,
        "mistake_cnt": mistake_cnt,
    }


def postprocess_mistake_fragment(
    raw_html: str,
    math_html_list: list[str],
    mmd_rendered: list[dict[str, str]],
) -> str:
    """Post-process an HTML fragment inside a mistake card (math, mermaid, tables, callouts)."""
    if not raw_html.strip():
        return ""
    html_with_math = re.sub(r"@@MATH_(\d+)@@", lambda m: math_html_list[int(m.group(1))], raw_html)
    soup = BeautifulSoup(html_with_math, "html.parser")

    # Mermaid placeholders
    for ph in soup.select(".mermaid-placeholder"):
        idx = int(ph["data-mmd-idx"])
        mmd = mmd_rendered[idx]
        card = soup.new_tag("div", attrs={"class": "mermaid-card"})
        bar = soup.new_tag("div", attrs={"class": "diagram-bar"})
        title = soup.new_tag("span", attrs={"class": "diagram-bar-title"})
        title.string = "📊 逻辑流程图 (Mermaid)"
        acts = soup.new_tag("div", attrs={"class": "diagram-actions"})
        b_src = soup.new_tag("button", attrs={"type": "button", "class": "icon-btn js-toggle-mmd-src"})
        b_src.string = "</> 源码"
        b_zoom = soup.new_tag("button", attrs={"type": "button", "class": "icon-btn js-zoom-mmd"})
        b_zoom.string = "🔍 全屏缩放"
        acts.extend([b_src, b_zoom])
        bar.extend([title, acts])

        render_div = soup.new_tag("div", attrs={"class": "mermaid-render"})
        render_div.append(BeautifulSoup(f'<div class="mmd-svg-light">{mmd["light"]}</div>', "html.parser"))
        render_div.append(BeautifulSoup(f'<div class="mmd-svg-dark">{mmd["dark"]}</div>', "html.parser"))
        src_wrap = soup.new_tag("div", attrs={"class": "mermaid-src-wrap"})
        pre = soup.new_tag("pre")
        pre.string = mmd["src"]
        src_wrap.append(pre)
        card.extend([bar, render_div, src_wrap])
        ph.replace_with(card)

    # Upgrade any GFM alert blockquotes inside mistake notes
    alert_meta = {
        "CAUTION": ("caution", "🚨 考纲警报"),
        "WARNING": ("warning", "⚠️ 极少考 / 易错预警"),
        "IMPORTANT": ("important", "📌 考场核心标记"),
        "TIP": ("tip", "💡 推导与口诀"),
        "NOTE": ("note", "📝 补充说明"),
    }
    for bq in list(soup.find_all("blockquote")):
        first_p = bq.find("p", recursive=False)
        if not first_p:
            continue
        txt = first_p.get_text()
        m_alert = re.match(r"^\s*\[!(CAUTION|WARNING|IMPORTANT|TIP|NOTE)\]\s*", txt)
        if not m_alert:
            continue
        kind = m_alert.group(1)
        cls_suffix, hdr_label = alert_meta[kind]
        for child in list(first_p.contents):
            if isinstance(child, NavigableString):
                child.replace_with(NavigableString(re.sub(r"^\s*\[!(CAUTION|WARNING|IMPORTANT|TIP|NOTE)\]\s*", "", str(child))))
                break
        if not first_p.get_text(strip=True) and not first_p.find():
            first_p.decompose()
        callout = soup.new_tag("div", attrs={"class": f"callout callout-{cls_suffix}"})
        hdr = soup.new_tag("div", attrs={"class": "callout-header"})
        hdr.string = hdr_label
        callout.append(hdr)
        for child in list(bq.contents):
            callout.append(child)
        bq.replace_with(callout)

    # Wrap tables cleanly for mobile horizontal scrolling
    for tbl in list(soup.find_all("table")):
        wrap = soup.new_tag("div", attrs={"class": "table-wrap"})
        tbl.replace_with(wrap)
        wrap.append(tbl)

    return str(soup)


def build_lecture_mistakes_html(
    doc: DocSpec,
    lec_cards: list[dict[str, Any]],
    rendered_parts: dict[str, dict[str, str]],
    meta: dict[str, Any],
) -> tuple[str, dict[str, Any] | None]:
    """Render the math-review-style blind-solve mistake appendix HTML for a lecture page."""
    if not doc.slug.startswith("L") or doc.slug == "L00":
        return "", None

    years_done = meta.get("years_completed") or []
    y_min = min(years_done) if years_done else 2009
    y_max = max(years_done) if years_done else 2024
    y_span = f"{y_min}–{y_max}"
    pending = meta["pending_years"] if "pending_years" in meta else [2025, 2026]
    pending_str = " / ".join(str(y) for y in pending)

    if not lec_cards:
        empty_desc = (
            f"{y_span} 年统考真题中，归属于本讲考点的题目已全数做对（0 错题）。后续完成 <strong>{html.escape(pending_str)}</strong> 真题模考后，只需运行 <code>py -3.11 tools/extract_408_mistakes.py &amp;&amp; py -3.11 tools/build_site.py</code>，新增错题即会自动盲刷挂载至本区。"
            if pending
            else f"{y_span} 年全部 {len(years_done)} 套统考真题中，归属于本讲考点的题目已全数做对（0 错题），继续保持手感即可！"
        )
        sec_html = f"""
<section class="mistakes-appendix mistakes-empty" id="sec-mistakes-wrap" data-study-tag="mistake">
  <h2 id="sec-mistakes">
    <span class="heading-text">🏆 本节实考错题复盘（{y_span} 零错题）</span>
  </h2>
  <div class="callout callout-tip">
    <div class="callout-header">🌟 全真模考零失分保持中</div>
    <p>{empty_desc}</p>
  </div>
</section>
"""
        return sec_html, {"id": "sec-mistakes", "text": "🏆 本节实考错题复盘 (0题)", "level": 2}

    total_n = len(lec_cards)
    choice_n = sum(1 for c in lec_cards if c["qtype"] == "choice")
    big_n = sum(1 for c in lec_cards if c["qtype"] == "big")
    daily_n = sum(1 for c in lec_cards if c["qtype"] == "daily")

    filter_btns = [f'<button type="button" class="pill-btn active" data-mfilter="all">全部 ({total_n})</button>']
    if choice_n:
        filter_btns.append(f'<button type="button" class="pill-btn" data-mfilter="choice">选择 ({choice_n})</button>')
    if big_n:
        filter_btns.append(f'<button type="button" class="pill-btn" data-mfilter="big">大题 ({big_n})</button>')
    if daily_n:
        filter_btns.append(f'<button type="button" class="pill-btn" data-mfilter="daily">日常 ({daily_n})</button>')
    filter_btns.append('<button type="button" class="pill-btn" data-mfilter="undone">⬜ 仅未打卡</button>')

    cards_html: list[str] = []
    type_label_map = {"choice": "选择", "big": "大题", "daily": "日常盲区"}
    for idx, c in enumerate(lec_cards, 1):
        cid = c["id"]
        parts = rendered_parts[cid]
        qtype_zh = type_label_map.get(c["qtype"], "真题")
        status_cls = f'status-{c["status_kind"]}'

        rel_html = "".join(
            f'<a class="q-rel-link" href="{html.escape(r)}.html#sec-mistakes" title="跨讲关联知识点">联动 {html.escape(r)}</a>'
            for r in (c.get("related_slugs") or [])
        )

        # Render any attached original exam figures cleanly inside the spoiler-free stem box
        figs_html = []
        for fidx, img_path in enumerate(c.get("diagrams") or [], 1):
            fig_title = f'{c["badge_label"]} 原卷附图' + (f" ({fidx})" if len(c["diagrams"]) > 1 else "")
            is_photo_cls = " is-photo" if img_path.lower().endswith((".jpg", ".jpeg", ".webp")) else ""
            figs_html.append(
                f'<figure class="diagram-figure mistake-fig{is_photo_cls}">'
                f'  <div class="diagram-bar">'
                f'    <span class="diagram-bar-title">🖼️ {html.escape(fig_title)}</span>'
                f'    <div class="diagram-actions"><button type="button" class="icon-btn js-zoom-fig">🔍 放大 / 拖拽缩放</button></div>'
                f'  </div>'
                f'  <div class="diagram-stage svg-light-bg">'
                f'    <img src="{html.escape(img_path)}" alt="{html.escape(fig_title)}">'
                f'  </div>'
                f'</figure>'
            )

        loss_bar = ""
        loss_html = parts.get("loss", "").strip()
        if loss_html.startswith("<p>") and loss_html.endswith("</p>"):
            loss_html = loss_html[3:-4]
        if loss_html or c.get("source_rel"):
            loss_txt = f'<span>🏷️ <strong>病灶诊断：</strong>{loss_html}</span>' if loss_html else ""
            src_txt = f'<span class="mistake-src-tag">归档：{html.escape(c.get("source_rel", ""))}</span>'
            loss_bar = f'<div class="mistake-loss-bar">{loss_txt}{src_txt}</div>'

        is_daily = c["qtype"] == "daily"
        stmt_figs = "" if is_daily else "".join(figs_html)
        fold_figs = "".join(figs_html) if is_daily else ""

        wrong_block = (
            f'<div class="ans-block wrong"><h4>❌ 考场错答还原与失分定位</h4>{parts["wrong"]}</div>'
            if parts["wrong"].strip()
            else ""
        )
        sol_block = (
            f'<div class="ans-block official"><h4>✅ 官方标准规范解答</h4>{parts["sol"]}</div>'
            if parts["sol"].strip()
            else ""
        )
        diag_block = (
            f'<div class="ans-block tip"><h4>💡 避坑口诀、机理纠偏与考后深挖</h4>{parts["diag"]}</div>'
            if parts["diag"].strip()
            else ""
        )

        score_pill = f'<span class="q-score-pill {status_cls}">{html.escape(c["score_str"])}</span>' if c.get("score_str") else ""
        title_html = parts.get("title", "").strip()
        if title_html.startswith("<p>") and title_html.endswith("</p>"):
            title_html = title_html[3:-4]
        if not title_html:
            title_html = html.escape(c["title"])

        cards_html.append(
            f'<article class="q-card {status_cls}" id="mistake-{html.escape(cid)}" data-mistake-id="{html.escape(cid)}" data-qtype="{html.escape(c["qtype"])}" data-status="{html.escape(c["status_kind"])}">'
            f'  <div class="q-header">'
            f'    <div class="q-meta-row">'
            f'      <span class="q-num">【{idx:02d}】</span>'
            f'      <span class="q-year-badge">{html.escape(c["badge_label"])} · {qtype_zh}</span>'
            f'      {score_pill}'
            f'      {rel_html}'
            f'    </div>'
            f'    <div class="q-title-row">'
            f'      <div class="q-title">{title_html}</div>'
            f'      <label class="q-check-label" title="独立重做彻底掌握后打勾">'
            f'        <input type="checkbox" class="q-check" data-mistake-id="{html.escape(cid)}">'
            f'        <span>已掌握打卡</span>'
            f'      </label>'
            f'    </div>'
            f'  </div>'
            f'  <div class="q-statement">'
            f'    {parts["stem"]}'
            f'    {stmt_figs}'
            f'  </div>'
            f'  <details class="fold-panel">'
            f'    <summary>👉 闭卷试做后，点击展开：考场错答还原、错因诊断与官方标准解答</summary>'
            f'    <div class="fold-body">'
            f'      {loss_bar}'
            f'      {fold_figs}'
            f'      {wrong_block}'
            f'      {sol_block}'
            f'      {diag_block}'
            f'    </div>'
            f'  </details>'
            f'</article>'
        )

    pending_note = (
        f'<div class="mistake-pending-banner">'
        f'<span>📌 已挂载 <strong>{y_span}</strong> 年统考真题实考错题（及日常盲区收集）；完成 <strong>{html.escape(pending_str)}</strong> 真题并生成错题集后，运行一键重建即可自动追加到本区。</span>'
        f'</div>'
        if pending
        else ""
    )

    sec_html = f"""
<section class="mistakes-appendix" id="sec-mistakes-wrap" data-study-tag="mistake">
  <h2 id="sec-mistakes">
    <span class="heading-text">📕 本节实考错题复盘（{total_n} 题 · 数学同款纯题盲刷）</span>
    <span class="heading-tools">
      <button type="button" class="bm-btn" data-bm-url="{html.escape(doc.slug)}.html#sec-mistakes" data-bm-title="📕 {html.escape(doc.badge)} 实考错题复盘 ({total_n}题)" data-bm-doc="{html.escape(doc.badge)} · {html.escape(doc.short_title)}">☆ 收藏</button>
    </span>
  </h2>
  {pending_note}
  <div class="mistake-toolbar" id="mistake-toolbar">
    <div class="mistake-filter-group">{"".join(filter_btns)}</div>
    <div class="mistake-actions-group">
      <span class="mistake-progress-pill">本讲已刷 <strong class="js-lec-mistake-done">0</strong> / {total_n}</span>
      <button type="button" class="pill-btn" id="btn-fold-all-mistakes">📂 全部折叠</button>
      <button type="button" class="pill-btn" id="btn-unfold-all-mistakes">📖 全部展开</button>
    </div>
  </div>
  <div class="mistake-cards-list" id="mistake-cards-list">
    {"".join(cards_html)}
  </div>
  <div class="mistake-empty-filter" id="mistake-empty-filter" hidden>当前筛选条件下暂无错题卡片（点击「全部」查看本讲全部错题）。</div>
</section>
"""
    return sec_html, {"id": "sec-mistakes", "text": f"📕 本节实考错题复盘 ({total_n}题)", "level": 2}


def render_sidebar(active_slug: str, doc_stats: dict[str, dict[str, Any]]) -> str:
    groups_html = []
    for g_key, g_title in GROUPS:
        items_html = []
        for d in DOCS:
            if d.group != g_key:
                continue
            st = doc_stats.get(d.slug, {})
            c_cnt = st.get("caution_cnt", 0)
            w_cnt = st.get("warning_cnt", 0)
            badges = []
            if c_cnt:
                badges.append(f'<span title="{c_cnt}项零考警报">🚨</span>')
            elif w_cnt:
                badges.append(f'<span title="{w_cnt}项极少考预警">⚠️</span>')
            active_cls = "active" if d.slug == active_slug else ""
            items_html.append(
                f'<a class="nav-item {active_cls}" href="{d.slug}.html" data-slug="{d.slug}">'
                f'<span class="nav-code">{html.escape(d.badge)}</span>'
                f'<span class="nav-label">{html.escape(d.short_title)}</span>'
                f'<span class="nav-badges">{"".join(badges)}<span class="nav-done-dot">✓</span></span>'
                f"</a>"
            )
        groups_html.append(
            f'<div class="nav-group">'
            f'<div class="nav-group-title"><span>{html.escape(g_title)}</span></div>'
            f'{"".join(items_html)}'
            f"</div>"
        )

    home_active = "active" if active_slug == "index" else ""
    return f"""
<aside class="sidebar" id="sidebar">
  <div class="sidebar-brand">
    <div class="brand-row">
      <a class="brand-title" href="index.html">
        <span class="brand-logo">408</span>
        <span>系统贯通 · 冲刺台</span>
      </a>
    </div>
    <div class="sidebar-status">
      <div class="countdown-row">
        <span class="countdown-badge js-countdown">距初试 17 天</span>
        <span>已掌握 <strong class="js-mastery-count">0 / {len(DOCS)}</strong></span>
      </div>
      <div class="mastery-bar-track"><div class="mastery-bar-fill"></div></div>
    </div>
  </div>
  <nav class="sidebar-scroll" aria-label="课程目录">
    <a class="nav-home-link {home_active}" href="index.html">🏠 考前冲刺总控台 (主页)</a>
    {"".join(groups_html)}
  </nav>
</aside>
<div class="sidebar-overlay" id="sidebar-overlay"></div>
"""


def render_common_chrome() -> str:
    return """
<div class="modal-backdrop" id="search-backdrop" role="dialog" aria-modal="true" aria-label="全库检索">
  <div class="search-modal">
    <div class="search-input-row">
      <span>🔍</span>
      <input id="search-input" type="text" placeholder="输入真题号（如 2020 Q46）、考点（如 VIPT / 红黑树 / 零窗口）或关键词…" autocomplete="off">
      <span class="kbd">ESC</span>
    </div>
    <div class="search-tabs">
      <button type="button" class="pill-btn active" data-search-tab="all">全部结果</button>
      <button type="button" class="pill-btn" data-search-tab="question">真题锚点</button>
      <button type="button" class="pill-btn" data-search-tab="mistake">🔥 个人踩坑</button>
      <button type="button" class="pill-btn" data-search-tab="heading">小节标题</button>
    </div>
    <div class="search-results" id="search-results"></div>
  </div>
</div>

<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="图表放大查看">
  <div class="lightbox-bar">
    <span class="lightbox-title" id="lightbox-title">图表全屏查看</span>
    <div class="lightbox-controls">
      <button type="button" id="lb-zoom-out">−</button>
      <button type="button" id="lb-zoom-reset"><span id="lightbox-zoom-label">100%</span></button>
      <button type="button" id="lb-zoom-in">+</button>
      <button type="button" id="lb-close">✕ 关闭 (Esc)</button>
    </div>
  </div>
  <div class="lightbox-stage" id="lightbox-stage">
    <div class="lightbox-inner" id="lightbox-inner"></div>
  </div>
</div>
"""


def render_topbar(is_home: bool, crumb: str) -> str:
    study_btns = (
        ""
        if is_home
        else """
      <button type="button" class="pill-btn" id="btn-toggle-blindspots" title="仅显示零考/极少考盲区与个人踩坑">🚨 只看盲区/踩坑</button>
      <button type="button" class="pill-btn" id="btn-toggle-recall" title="遮盖答案与结论进行主动回忆">🧠 自测遮罩</button>
      <button type="button" class="pill-btn" id="btn-toggle-mastery">○ 标记已掌握</button>
"""
    )
    return f"""
<header class="topbar">
  <div class="topbar-left">
    <button type="button" class="icon-btn" id="btn-sidebar-toggle" title="折叠/展开目录">☰ 目录</button>
    <span class="topbar-crumb">{html.escape(crumb)}</span>
  </div>
  <div class="topbar-right">
    <button type="button" class="search-trigger" id="btn-open-search">
      <span>🔍 全库/真题检索</span>
      <span class="kbd">Ctrl+K</span>
    </button>
    {study_btns}
    <div class="theme-seg" role="group" aria-label="阅读主题">
      <button type="button" data-set-theme="light" title="晴空纸墨 (日间)">☀️ 日间</button>
      <button type="button" data-set-theme="sepia" title="护眼羊皮 (暖纸)">📜 护眼</button>
      <button type="button" data-set-theme="dark" title="深夜暗夜">🌙 暗夜</button>
    </div>
    <div class="popover-wrap">
      <button type="button" class="icon-btn" id="btn-bookmarks">★ 收藏 (<span class="js-bm-count">0</span>)</button>
      <div class="popover-panel" id="popover-bookmarks" style="width:330px;max-height:420px;overflow-y:auto;">
        <div class="pop-label">重点收藏书签</div>
        <div id="bookmarks-list"></div>
      </div>
    </div>
    <div class="popover-wrap">
      <button type="button" class="icon-btn" id="btn-settings" title="阅读排版设置">Aa 设置</button>
      <div class="popover-panel" id="popover-settings">
        <div class="pop-row">
          <span class="pop-label">正文字号</span>
          <div class="pop-btn-row">
            <button type="button" class="pill-btn" data-set-font="15px">紧凑</button>
            <button type="button" class="pill-btn" data-set-font="16px">标准</button>
            <button type="button" class="pill-btn" data-set-font="17.5px">大字</button>
          </div>
        </div>
        <div class="pop-row">
          <span class="pop-label">阅读栏宽度</span>
          <div class="pop-btn-row">
            <button type="button" class="pill-btn" data-set-width="880px">标准专注</button>
            <button type="button" class="pill-btn" data-set-width="1140px">宽屏表格</button>
          </div>
        </div>
        <div class="pop-row">
          <span class="pop-label">复习进度备份</span>
          <div class="pop-btn-row">
            <button type="button" class="pill-btn" id="btn-export-progress">⬇ 导出 JSON</button>
            <button type="button" class="pill-btn" id="btn-import-progress">⬆ 导入恢复</button>
            <input type="file" id="input-import-progress" accept=".json" hidden>
          </div>
        </div>
      </div>
    </div>
  </div>
</header>
"""


HEAD_THEME_SNIPPET = """<script>
try {
  const p = JSON.parse(localStorage.getItem('kaoyan408_prefs_v1') || '{}');
  if (p.theme) document.documentElement.setAttribute('data-theme', p.theme);
  if (p.fontSize) document.documentElement.style.setProperty('--reader-font-size', p.fontSize);
  if (p.maxWidth) document.documentElement.style.setProperty('--reader-max-width', p.maxWidth);
} catch(e) {}
</script>"""


def render_doc_page(
    doc: DocSpec,
    idx: int,
    processed: dict[str, Any],
    doc_stats: dict[str, dict[str, Any]],
) -> str:
    prev_doc = DOCS[idx - 1] if idx > 0 else None
    next_doc = DOCS[idx + 1] if idx + 1 < len(DOCS) else None

    toc_links = "\n".join(
        f'<li><a class="toc-link lv-{t["level"]}" href="#{html.escape(t["id"])}">{html.escape(t["text"])}</a></li>'
        for t in processed["toc"]
    )

    prev_html = (
        f'<a class="pager-card prev" href="{prev_doc.slug}.html">'
        f'<span class="pager-dir">← 上一讲</span>'
        f'<span class="pager-title">{html.escape(prev_doc.badge)} · {html.escape(prev_doc.short_title)}</span>'
        f"</a>"
        if prev_doc
        else '<a class="pager-card prev" href="index.html"><span class="pager-dir">← 返回主页</span><span class="pager-title">408 考前冲刺总控台</span></a>'
    )
    next_html = (
        f'<a class="pager-card next" href="{next_doc.slug}.html">'
        f'<span class="pager-dir">下一讲 →</span>'
        f'<span class="pager-title">{html.escape(next_doc.badge)} · {html.escape(next_doc.short_title)}</span>'
        f"</a>"
        if next_doc
        else '<a class="pager-card next" href="index.html"><span class="pager-dir">全套通关 · 回总控台 →</span><span class="pager-title">408 考前冲刺总控台</span></a>'
    )

    badges = [
        f'<span class="doc-badge primary">{html.escape(doc.badge)} · {html.escape(doc.subject)}</span>',
        f'<span class="doc-badge">约 {processed["char_count"]:,} 字 · 预计 {processed["est_mins"]} 分钟</span>',
    ]
    if processed["caution_cnt"]:
        badges.append(f'<span class="doc-badge caution">🚨 {processed["caution_cnt"]} 处零考盲区警报</span>')
    if processed["warning_cnt"]:
        badges.append(f'<span class="doc-badge warning">⚠️ {processed["warning_cnt"]} 处极少考预警</span>')
    if processed["mistake_cnt"]:
        badges.append(f'<span class="doc-badge mistake">🔥 {processed["mistake_cnt"]} 处个人踩坑锚点</span>')
    if processed.get("attached_mistake_cnt"):
        badges.append(
            f'<a class="doc-badge mistake" href="#sec-mistakes" style="text-decoration:none;">'
            f'📕 实考错题 {processed["attached_mistake_cnt"]} 题 ↓</a>'
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(doc.badge)} {html.escape(doc.short_title)} · 408 大纲系统贯通</title>
{HEAD_THEME_SNIPPET}
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-slug="{doc.slug}" data-badge="{html.escape(doc.badge)}">
<div class="read-progress" id="read-progress"></div>
<div class="app-shell">
  {render_sidebar(doc.slug, doc_stats)}
  <div class="main-wrap">
    {render_topbar(False, f"{doc.badge} · {doc.short_title}")}
    <div class="content-body">
      <main class="article-wrap">
        <article class="article-card">
          <div class="doc-hero">
            <div class="doc-badges">{"".join(badges)}</div>
          </div>
          <div class="mode-banner blindspot-banner">
            <span>🚨 当前处于【只看盲区 / 踩坑】视图：已过滤常规内容，仅保留零考警报、极少考预警与个人实考踩坑。</span>
            <div class="mode-banner-actions">
              <button type="button" class="pill-btn" id="btn-reset-filter">恢复完整讲义</button>
            </div>
          </div>
          <div class="mode-banner recall-banner">
            <span>🧠 当前处于【主动回忆自测】模式：真题结论、口径对撞与老师自问自答已遮盖，先思考再点击揭晓。</span>
            <div class="mode-banner-actions">
              <button type="button" class="pill-btn" id="btn-recall-reveal-all">👁️ 全部揭晓</button>
              <button type="button" class="pill-btn" id="btn-recall-hide-all">🙈 全部遮盖</button>
            </div>
          </div>
          <div class="md-body" id="doc-md-body">
            {processed["html"]}
            <div class="filter-empty-note" id="filter-empty-note">
              本讲暂无标注为「🚨 零考 / ⚠️ 极少考 / 🔥 个人踩坑」的独立段落。点击上方「恢复完整讲义」即可返回正常阅读。
            </div>
          </div>
        </article>
        <nav class="chapter-pager" aria-label="章节切换">
          {prev_html}
          {next_html}
        </nav>
      </main>
      <aside class="toc-panel" aria-label="本讲目录">
        <div class="toc-title"><span>本讲大纲导览</span></div>
        <ul class="toc-list">{toc_links}</ul>
      </aside>
    </div>
  </div>
</div>
{render_common_chrome()}
<script src="assets/search-index.js"></script>
<script src="assets/app.js"></script>
</body>
</html>
"""


def render_home_page(
    doc_stats: dict[str, dict[str, Any]],
    total_questions: int,
    total_mistakes: int,
    total_mistake_cards: int,
    mistakes_meta: dict[str, Any],
) -> str:
    tiles_html = []
    for d in DOCS:
        st = doc_stats[d.slug]
        extra = []
        if st["caution_cnt"]:
            extra.append(f'<span class="doc-badge caution">🚨 {st["caution_cnt"]} 零考</span>')
        if st["warning_cnt"]:
            extra.append(f'<span class="doc-badge warning">⚠️ {st["warning_cnt"]} 极少考</span>')
        if st["mistake_cnt"]:
            extra.append(f'<span class="doc-badge mistake">🔥 {st["mistake_cnt"]} 踩坑</span>')
        if d.slug.startswith("L") and d.slug != "L00":
            am_cnt = st.get("attached_mistake_cnt", 0)
            if am_cnt:
                extra.append(
                    f'<a class="doc-badge mistake" href="{d.slug}.html#sec-mistakes" style="text-decoration:none;">'
                    f'📕 错题 {am_cnt}</a>'
                )
            else:
                extra.append(
                    f'<a class="doc-badge tip" href="{d.slug}.html#sec-mistakes" style="text-decoration:none;background:var(--tip-bg);color:var(--tip-text);border-color:var(--tip-border);">'
                    f'🏆 0错</a>'
                )
        tiles_html.append(
            f'<div class="doc-tile" data-slug="{d.slug}">'
            f'  <div class="doc-tile-head">'
            f'    <a class="doc-tile-link" href="{d.slug}.html"><span class="nav-code">{html.escape(d.badge)}</span> {html.escape(d.short_title)}</a>'
            f'    <label title="标记已掌握" style="cursor:pointer;display:flex;align-items:center;"><input type="checkbox"></label>'
            f'  </div>'
            f'  <div class="doc-tile-meta">'
            f'    <span>{d.subject}</span><span>·</span><span>约 {st["est_mins"]} 分钟</span>'
            f'    {"".join(extra)}'
            f'  </div>'
            f'</div>'
        )

    pending_yrs = mistakes_meta.get("pending_years") or []
    pending_badge = (
        f'（待补 {" / ".join(str(y) for y in pending_yrs)}）'
        if pending_yrs
        else "（09–26 全收录）"
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>408 大纲系统贯通 · 考前不看教材终极复习控制台</title>
{HEAD_THEME_SNIPPET}
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-slug="index" data-badge="主页">
<div class="app-shell">
  {render_sidebar("index", doc_stats)}
  <div class="main-wrap">
    {render_topbar(True, "考前不看教材 · 终极总复习控制台")}
    <main class="cockpit-wrap">
      <section class="hero-banner">
        <div>
          <span class="hero-kicker">2027 考研 408 · 考前不看教材自足复习系统 v2.0</span>
          <h1 class="hero-title">408 大纲系统贯通 · 终极阅读与防爆控制台</h1>
          <p class="hero-sub" id="sprint-phase-text">第 1 轮 · 系统通读扫盲期（精读 L01~L15 高危警报 + 个人实考踩坑）</p>
          <div class="hero-actions">
            <a class="cta-btn primary" id="btn-resume-reading" href="01-blindspots.html">开始刷：01 零考红宝书</a>
            <button type="button" class="cta-btn" id="btn-cockpit-search">🔍 Ctrl+K 搜任意真题 / 考点</button>
            <a class="cta-btn" href="03-cheatsheet.html">⚡ 48h 速查口袋书</a>
          </div>
        </div>
        <div class="stats-panel">
          <div class="stat-box">
            <div class="stat-num js-countdown-num" style="color:var(--caution-border);">17</div>
            <div class="stat-lbl">距 2026-12-19 初试 (天)</div>
          </div>
          <div class="stat-box">
            <div class="stat-num js-mastery-count">0 / {len(DOCS)}</div>
            <div class="stat-lbl">全库讲义复习打卡</div>
          </div>
          <div class="stat-box">
            <div class="stat-num">{total_questions}+</div>
            <div class="stat-lbl">已锚定 09–25 真题条目</div>
          </div>
          <div class="stat-box">
            <div class="stat-num">{total_mistakes}</div>
            <div class="stat-lbl">个人实考踩坑直达雷达</div>
          </div>
          <div class="stat-box stat-box-wide">
            <div class="stat-num js-mistake-total-done" style="color:var(--accent);">0 / {total_mistake_cards}</div>
            <div class="stat-lbl">📕 实考错题盲刷通关打卡 {html.escape(pending_badge)}</div>
          </div>
        </div>
      </section>

      <section class="cockpit-sec">
        <div class="sec-head">
          <h2>🚀 考前冲刺防爆四件套（不看教材直达入口）</h2>
        </div>
        <div class="pack-grid">
          <a class="pack-card" href="01-blindspots.html">
            <div class="pack-card-top"><span class="pack-card-title">📕 01 · 零考与极少考红宝书</span><span class="doc-badge caution">22+30 项</span></div>
            <div class="pack-card-desc">17 年真题 0 次未考 + 1~2 次孤例未考切面全穿透，专防 2027 冷门偷袭。</div>
          </a>
          <a class="pack-card" href="02-pitfalls.html">
            <div class="pack-card-top"><span class="pack-card-title">🛡️ 02 · 官方口径·勘误·个人避坑</span><span class="doc-badge mistake">避雷总录</span></div>
            <div class="pack-card-desc">18 条 408 官口径 + 10 处王道 2027 勘误 + 13 套实考错题 6 大病灶簇。</div>
          </a>
          <a class="pack-card" href="03-cheatsheet.html">
            <div class="pack-card-top"><span class="pack-card-title">⚡ 03 · 考前 48 小时速查口袋书</span><span class="doc-badge primary">考场模板</span></div>
            <div class="pack-card-desc">四科必背公式常数、排序总表、熟知端口与八大综合大题满分模板。</div>
          </a>
          <a class="pack-card" href="00-master.html">
            <div class="pack-card-top"><span class="pack-card-title">🧭 00 · 总控手册与大纲矩阵</span><span class="doc-badge">100% 覆盖</span></div>
            <div class="pack-card-desc">16 讲全量总纲、2027 考纲逐条覆盖打勾矩阵与黑书超纲刹车表。</div>
          </a>
        </div>
      </section>

      <section class="cockpit-sec">
        <div class="sec-head">
          <h2>🧭 交互式系统视图：纵向栈 × 八大母题（防过拟合核心）</h2>
        </div>
        <div class="explorer-grid">
          <div class="panel-box" id="stack-explorer">
            <div style="font-weight:800;margin-bottom:10px;color:var(--text-strong);">从硅到应用：点击任意层看「出题接缝」</div>
            <div class="stack-split">
              <div class="stack-list" id="stack-list"></div>
              <div class="motif-detail" id="stack-detail"></div>
            </div>
          </div>
          <div class="panel-box">
            <div style="font-weight:800;margin-bottom:10px;color:var(--text-strong);">八条生成母题 M1 ~ M8：点选查看四科同构</div>
            <div class="motif-pills" id="motif-pills"></div>
            <div class="motif-detail" id="motif-detail"></div>
          </div>
        </div>
      </section>

      <section class="cockpit-sec">
        <div class="sec-head">
          <h2>🔥 个人实考踩坑全库雷达（点击直接跳转原题行）</h2>
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            <span class="doc-badge mistake" id="mistake-radar-count">0 条</span>
            <button type="button" class="pill-btn active" data-mistake-subj="ALL">全部</button>
            <button type="button" class="pill-btn" data-mistake-subj="DS">DS</button>
            <button type="button" class="pill-btn" data-mistake-subj="CO">CO</button>
            <button type="button" class="pill-btn" data-mistake-subj="OS">OS</button>
            <button type="button" class="pill-btn" data-mistake-subj="CN">CN</button>
          </div>
        </div>
        <div class="mistake-list" id="mistake-radar-list"></div>
      </section>

      <section class="cockpit-sec">
        <div class="sec-head">
          <h2>📚 全库 29 份讲义打卡导航（勾选记录本地持久保存）</h2>
        </div>
        <div class="doc-grid">
          {"".join(tiles_html)}
        </div>
      </section>
    </main>
  </div>
</div>
{render_common_chrome()}
<script src="assets/search-index.js"></script>
<script src="assets/app.js"></script>
</body>
</html>
"""


def main() -> None:
    print("[1/5] Copying local KaTeX and custom SVG/PNG assets...")
    copy_static_assets()

    print("[2/5] Parsing 29 markdown files & extracting math / Mermaid...")
    mmd_collector: list[str] = []
    md_renderer = create_markdown_renderer(mmd_collector)

    all_math: list[dict[str, Any]] = []
    doc_intermediate: list[dict[str, Any]] = []

    for doc in DOCS:
        src_path = ROOT_DIR / doc.filename
        raw_md = src_path.read_text(encoding="utf-8")
        raw_md = rewrite_internal_links(raw_md)
        protected_md, doc_math, _ = extract_math_and_mermaid(raw_md)
        offset = len(all_math)
        all_math.extend(doc_math)

        # Shift token indices for global batch KaTeX rendering
        if offset > 0:
            protected_md = re.sub(
                r"@@MATH_(\d+)@@",
                lambda m: f"@@MATH_{int(m.group(1)) + offset}@@",
                protected_md,
            )

        raw_html = md_renderer.render(protected_md)
        doc_intermediate.append({"doc": doc, "raw_html": raw_html})

    # Load attached mistake bank (2009–2024 + daily blindspots, auto-ready for 2025/2026)
    mistakes_data: dict[str, Any] = {"meta": {}, "cards": []}
    if MISTAKES_JSON_PATH.exists():
        mistakes_data = json.loads(MISTAKES_JSON_PATH.read_text(encoding="utf-8"))
    mistake_cards: list[dict[str, Any]] = mistakes_data.get("cards", [])
    mistakes_meta: dict[str, Any] = mistakes_data.get("meta", {})

    mistake_raw_parts: dict[str, dict[str, str]] = {}
    for card in mistake_cards:
        rendered_fields: dict[str, str] = {}
        for fkey, md_key in (("stem", "stem_md"), ("wrong", "wrong_trace_md"), ("sol", "solution_md"), ("diag", "diagnosis_md"), ("loss", "loss_tag"), ("title", "title")):
            fld_md = card.get(md_key, "") or ""
            if not fld_md.strip():
                rendered_fields[fkey] = ""
                continue
            prot, m_items, _ = extract_math_and_mermaid(fld_md)
            off = len(all_math)
            all_math.extend(m_items)
            if off > 0:
                prot = re.sub(r"@@MATH_(\d+)@@", lambda m: f"@@MATH_{int(m.group(1)) + off}@@", prot)
            rendered_fields[fkey] = md_renderer.render(prot)
        mistake_raw_parts[card["id"]] = rendered_fields

    print(f"[3/5] Batch rendering {len(all_math)} KaTeX formulas via Node...")
    math_html_list = render_all_katex(all_math)

    print(f"[4/5] Batch rendering {len(mmd_collector)} Mermaid diagrams (Light+Dark) via Playwright...")
    mmd_rendered = render_all_mermaid(mmd_collector)

    print("[5/5] Post-processing AST, building search index & writing HTML pages...")
    mistake_final_parts: dict[str, dict[str, str]] = {}
    for cid, rdict in mistake_raw_parts.items():
        mistake_final_parts[cid] = {
            k: postprocess_mistake_fragment(v, math_html_list, mmd_rendered)
            for k, v in rdict.items()
        }

    cards_by_slug: dict[str, list[dict[str, Any]]] = {}
    for card in mistake_cards:
        cards_by_slug.setdefault(card["lecture_slug"], []).append(card)

    search_index: list[dict[str, Any]] = []
    mistakes_index: list[dict[str, Any]] = []
    doc_processed: list[dict[str, Any]] = []
    doc_stats: dict[str, dict[str, Any]] = {}

    for item in doc_intermediate:
        doc: DocSpec = item["doc"]
        proc = postprocess_html(
            item["raw_html"],
            doc,
            math_html_list,
            mmd_rendered,
            search_index,
            mistakes_index,
        )
        lec_cards = cards_by_slug.get(doc.slug, [])
        sec_html, sec_toc = build_lecture_mistakes_html(doc, lec_cards, mistake_final_parts, mistakes_meta)
        if sec_html:
            proc["html"] = proc["html"] + "\n" + sec_html
            if sec_toc:
                proc["toc"].append(sec_toc)
            for card in lec_cards:
                search_index.append(
                    {
                        "type": "mistake",
                        "slug": doc.slug,
                        "badge": card["badge_label"],
                        "docTitle": f"{doc.badge} · 实考错题盲刷",
                        "title": f"{card['badge_label']} {card['title']}",
                        "qid": f"{card['year']}-Q{card['qnum']:02d}" if card.get("qnum") else card["badge_label"],
                        "url": f"{doc.slug}.html#mistake-{card['id']}",
                        "snippet": f"[{card.get('score_str', '实考错题')}] {card.get('loss_tag') or card['title']}",
                    }
                )
        proc["attached_mistake_cnt"] = len(lec_cards)
        doc_processed.append(proc)
        doc_stats[doc.slug] = {
            "char_count": proc["char_count"],
            "est_mins": proc["est_mins"],
            "caution_cnt": proc["caution_cnt"],
            "warning_cnt": proc["warning_cnt"],
            "mistake_cnt": proc["mistake_cnt"],
            "attached_mistake_cnt": len(lec_cards),
        }

    # Order doc entries at top of search index cleanly
    docs_entries = [x for x in search_index if x["type"] == "doc"]
    other_entries = [x for x in search_index if x["type"] != "doc"]
    docs_entries.reverse()
    final_search_index = docs_entries + other_entries

    for idx, doc in enumerate(DOCS):
        out_html = render_doc_page(doc, idx, doc_processed[idx], doc_stats)
        (WEB_DIR / f"{doc.slug}.html").write_text(out_html, encoding="utf-8")

    q_count = sum(1 for x in final_search_index if x["type"] == "question")
    home_html = render_home_page(doc_stats, q_count, len(mistakes_index), len(mistake_cards), mistakes_meta)
    (WEB_DIR / "index.html").write_text(home_html, encoding="utf-8")

    # Write search-index.js (works on both file:// and http://)
    docs_meta = [
        {
            "slug": d.slug,
            "badge": d.badge,
            "short_title": d.short_title,
            "group": d.group,
            "subject": d.subject,
        }
        for d in DOCS
    ]
    index_js = (
        f"window.__DOCS__ = {json.dumps(docs_meta, ensure_ascii=False)};\n"
        f"window.__STACK_LAYERS__ = {json.dumps(STACK_LAYERS, ensure_ascii=False)};\n"
        f"window.__MOTIFS__ = {json.dumps(MOTIFS, ensure_ascii=False)};\n"
        f"window.__MISTAKES_INDEX__ = {json.dumps(mistakes_index, ensure_ascii=False)};\n"
        f"window.__MISTAKE_CARDS_TOTAL__ = {len(mistake_cards)};\n"
        f"window.__SEARCH_INDEX__ = {json.dumps(final_search_index, ensure_ascii=False)};\n"
    )
    (ASSETS_DIR / "search-index.js").write_text(index_js, encoding="utf-8")

    # Root launcher HTML for one-click opening
    launcher_html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="0; url=web/index.html">
<title>正在打开 408 大纲系统贯通网站…</title>
</head>
<body style="font-family:sans-serif;padding:40px;text-align:center;">
  <p>正在进入 <a href="web/index.html">408 大纲系统贯通 · 复习控制台</a>…</p>
  <script>location.replace("web/index.html");</script>
</body>
</html>
"""
    (ROOT_DIR / "打开408复习网站.html").write_text(launcher_html, encoding="utf-8")

    print(
        f"DONE! Built {len(DOCS) + 1} pages in {WEB_DIR}\n"
        f"  Math: {len(all_math)} | Mermaid: {len(mmd_collector)} | "
        f"Questions indexed: {q_count} | Mistakes: {len(mistakes_index)} | "
        f"Search index entries: {len(final_search_index)}"
    )


if __name__ == "__main__":
    main()

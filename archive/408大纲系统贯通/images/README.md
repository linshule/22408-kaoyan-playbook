# 图源台账

每张图记一行，方便以后回查出处。**自绘图不需要记，截图必须记。**

| 文件 | 类型 | 来源 | 用途 |
| :--- | :--: | :--- | :--- |
| `L01P1_seq_vs_link.svg` | 自绘 | 按 408 考纲口径绘制 | L01-P1：顺序表与链表的地址来源对比 |
| `L01P2_circular_queue.svg` | 自绘 | 按 408 考纲口径绘制 | L01-P2：`front==rear` 二义性与三套补信息方案 |
| `ref_CSAPP_p461_图6-24总线结构.png` | 截图 | CSAPP 第 3 版，书页 425 / 图 6-24（PDF p461，dpi=150） | 存储器层次总表 + L1 Cache 总线结构（L07 备用） |
| `ref_OSC_ch10_基本概念.png` | 截图 | OS Concepts 第 10 版官方幻灯片 ch10 第 12 张 | 请求分页的基本概念（L08 备用） |

---

## 截图工具

`tools/snap.py`，三个子命令：

```bash
# 只看某页文字（定位用）
py -3.11 tools/snap.py peek "../408参考书/某书.pdf" 461

# PDF 截图，可整页可裁剪
py -3.11 tools/snap.py pdf "../408参考书/某书.pdf" 461 --out images/ref_xxx.png --dpi 200
py -3.11 tools/snap.py pdf "../408参考书/某书.pdf" 461 --box 0.05,0.30,0.95,0.62 --out images/ref_xxx.png

# PPTX 导幻灯片
py -3.11 tools/snap.py pptx "../408参考书/OSConcepts官方幻灯片/ch10.pptx" 12,13 --outdir images --prefix ref_OSC_ch10
```

**dpi 参考**：整页看版式 150；看正文 200；看公式/小字 400。

**注意**：截图仅用于个人学习笔记，不对外分发。

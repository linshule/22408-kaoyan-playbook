---
trigger: model_decision
description: 考研可视化配图守则：在对话讲解数学几何/函数/积分区域、或408数据结构/硬件通路/协议时序/状态机，以及在Markdown讲义中配图时加载。优先在对话中使用generative_ui交互组件，严禁画臃肿的总结式思维导图。
---

# 考研精准可视化守则

配图的唯一目的是通过直观的几何、空间或时序结构降低理解成本，**不为画图而画图**。

## 1. 对话讲题：优先内嵌交互组件（`generative_ui`）
当对话中需要画图帮助理解（如数学二的函数图像/间断点/渐近线/二重积分区域换序/极坐标曲线，或 408 的树与堆演变/链表指针/TLB-Cache 寻址通路/TCP 拥塞窗口与握手时序）时，**主动使用 `generative_ui` 制作轻量自包含 HTML 组件并用 `<agent-embed>` 直接在对话中展示**（不要在聊天回复里塞本地 `C:/` 图片路径，聊天框无法渲染）：
- 首次制作前遵循 `generative_ui` 技能规范，文件写到当前会话 Artifact 目录（`UserFacing: true, RequestFeedback: false`）；
- 优先使用原生 `<svg>` / `<canvas>`，可配轻量滑块、临界点按钮或步进演示；
- 容器透明融入对话（`bg-transparent p-0 m-0`），总高度控制在 `<= 450px`（不用 `100vh`/`h-screen`），监听 `themechange` 适配明暗主题，不引入会被 CSP 拦截的外部 CDN。

## 2. 静态 `.md` 文档配图（错题本/讲义/报告）
Markdown 文档无法渲染 `<agent-embed>`，可按需使用**紧凑 Mermaid**（或同目录 Matplotlib PNG）：
- **只画真正有结构价值的具象图**：
  - 数据结构形态与算法操作（AVL 旋转、B 树分裂、链表断链、图拓扑）：紧凑 `flowchart`；
  - 硬件数据通路与地址映射（虚实地址切分、TLB/Cache/主存命中链）：紧凑 `flowchart`；
  - 报文时序交互（TCP 握手挥手、DNS/DHCP 交互）：`sequenceDiagram`；
  - 状态机迁移（进程五/七状态、TCP 11 状态）：`stateDiagram-v2`。
- **绝不画总结式思维导图 / 大纲知识树**：知识点汇总、考点脉络一律用 Markdown 缩进列表或对比表格呈现，防止 Mermaid 横向畸形拉伸。
- **防报错语法**：节点文案保持精炼，含括号/特殊符号一律用半角双引号包裹（如 `A["就绪 (Ready)"]`），节点内不写 HTML 标签。

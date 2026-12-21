# 考研数学二技能专用脚本集

本目录包含考研数学二学习助手的支持脚本，推荐使用 Python 3.11+ 运行（Windows 可用 `py -3.11`，其他平台用 `python3`）。

---

## 1. 环境自检 (`check_env.py`)

检查 Python 环境、SymPy/NumPy 库安装情况、技能参考卡完整性及本地可选教材路径。

```bash
python .agents/skills/kaoyan-math2/scripts/check_env.py
```

---

## 2. 符号计算与步骤核验引擎 (`math_solver.py`)

用于解题步骤核验、计算结果双重校验，防止推理计算笔误。

### ① 求极限与泰勒展开
```bash
# 求极限 (如 (sin x - x)/x^3 当 x->0)
python .agents/skills/kaoyan-math2/scripts/math_solver.py limit "(sin(x)-x)/x**3"

# 泰勒展开 (如 cos(x) 展开到 6 阶)
python .agents/skills/kaoyan-math2/scripts/math_solver.py taylor "cos(x)" -n 6
```

### ② 导数与积分
```bash
# 求导 (高阶导数，如求 2 阶导)
python .agents/skills/kaoyan-math2/scripts/math_solver.py diff "log(x+sqrt(1+x**2))" -n 2

# 不定积分
python .agents/skills/kaoyan-math2/scripts/math_solver.py int "1/(1+x**2)"

# 定积分
python .agents/skills/kaoyan-math2/scripts/math_solver.py int "sin(x)**2" -a 0 -b "pi"
```

### ③ 常微分方程求解
```bash
# 求解 y'' - 3y' + 2y = e^x
python .agents/skills/kaoyan-math2/scripts/math_solver.py ode "y.diff(x,2) - 3*y.diff(x) + 2*y - exp(x)"
```

### ④ 矩阵、行列式与二次型
```bash
# 计算矩阵的行列式、秩、特征值、相似对角化与正定性
python .agents/skills/kaoyan-math2/scripts/math_solver.py matrix "[[2,-1],[-1,2]]"
```

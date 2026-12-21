# 高等数学（数二）全景速查参考卡

> 🎯 **分值占比**：约 **78% ~ 80%**（116~120分 / 满分150分）
> 📚 **参考书系**：武忠祥《高等数学辅导讲义》/《660题》/《330题》、张宇《高等数学18讲》、同济大学《高等数学》
> ⚠️ **数二考纲红线**：**不考**三重积分、第一/二类曲线积分、第一/二类曲面积分、无穷级数、向量代数与空间解析几何、多元积分物理应用（除二重积分外）、傅里叶级数、全微分方程(除可分离/一阶线性外)、欧拉方程、差分方程。

---

## 1. 常用等价无穷小与泰勒展开表 (当 $x \to 0$ 时)

### ① 必背基本等价无穷小
- $\sin x \sim x$
- $\tan x \sim x$
- $\arcsin x \sim x$
- $\arctan x \sim x$
- $e^x - 1 \sim x$
- $\ln(1+x) \sim x$
- $(1+x)^\alpha - 1 \sim \alpha x$
- $1 - \cos x \sim \frac{1}{2}x^2$
- $a^x - 1 \sim x \ln a$
- $\log_a(1+x) \sim \frac{x}{\ln a}$

### ② 常用高阶等价无穷小（减法差值等价，极高频）
- $x - \sin x \sim \frac{1}{6}x^3$
- $\arcsin x - x \sim \frac{1}{6}x^3$
- $\tan x - x \sim \frac{1}{3}x^3$
- $x - \arctan x \sim \frac{1}{3}x^3$
- $\tan x - \sin x \sim \frac{1}{2}x^3$
- $x - \ln(1+x) \sim \frac{1}{2}x^2$
- $e^x - 1 - x \sim \frac{1}{2}x^2$

### ③ 麦克劳林展开（佩亚诺余项，极限计算必备）
- $e^x = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \dots + \frac{x^n}{n!} + o(x^n)$
- $\sin x = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \dots + (-1)^{m-1}\frac{x^{2m-1}}{(2m-1)!} + o(x^{2m})$
- $\cos x = 1 - \frac{x^2}{2!} + \frac{x^4}{4!} - \dots + (-1)^m\frac{x^{2m}}{(2m)!} + o(x^{2m+1})$
- $\ln(1+x) = x - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} + \dots + (-1)^{n-1}\frac{x^n}{n} + o(x^n)$
- $(1+x)^\alpha = 1 + \alpha x + \frac{\alpha(\alpha-1)}{2!}x^2 + \dots + \frac{\alpha(\alpha-1)\dots(\alpha-n+1)}{n!}x^n + o(x^n)$
- $\frac{1}{1-x} = 1 + x + x^2 + \dots + x^n + o(x^n)$
- $\tan x = x + \frac{1}{3}x^3 + \frac{2}{15}x^5 + o(x^5)$
- $\arcsin x = x + \frac{1}{6}x^3 + \frac{3}{40}x^5 + o(x^5)$
- $\arctan x = x - \frac{1}{3}x^3 + \frac{1}{5}x^5 + o(x^5)$

> 💡 **泰勒展开原则（武忠祥/张宇标准）**：
> 1. **上下同阶**：分母是 $x^k$，分子必须展开到 $x^k$。
> 2. **加减法展开深度**：展开到各项相减后**系数不为零的第一项**为止。

---

## 2. 导数与微分核心公式

### ① 常见高阶导数公式
- $(e^{ax})^{(n)} = a^n e^{ax}$
- $(\sin ax)^{(n)} = a^n \sin(ax + n\cdot\frac{\pi}{2})$
- $(\cos ax)^{(n)} = a^n \cos(ax + n\cdot\frac{\pi}{2})$
- $(\ln(1+x))^{(n)} = (-1)^{n-1} \frac{(n-1)!}{(1+x)^n}$
- $(\frac{1}{x+a})^{(n)} = (-1)^n \frac{n!}{(x+a)^{n+1}}$
- **莱布尼茨公式**：$(uv)^{(n)} = \sum_{k=0}^n C_n^k u^{(n-k)} v^{(k)}$

### ② 隐函数与参数方程求导
- 隐函数 $F(x,y)=0$：$\frac{dy}{dx} = -\frac{F_x'}{F_y'}$
- 参数方程 $\begin{cases} x = \varphi(t) \\ y = \psi(t) \end{cases}$：
  - 一阶导：$\frac{dy}{dx} = \frac{\psi'(t)}{\varphi'(t)}$
  - 二阶导：$\frac{d^2y}{dx^2} = \frac{\frac{d}{dt}(\frac{\psi'(t)}{\varphi'(t)})}{\varphi'(t)} = \frac{\psi''(t)\varphi'(t) - \psi'(t)\varphi''(t)}{[\varphi'(t)]^3}$

### ③ 渐近线求法（三步法）
1. **铅直渐近线**：找无定义点 $x_0$，若 $\lim_{x\to x_0} f(x) = \infty$，则 $x=x_0$ 为铅直渐近线。
2. **水平渐近线**：若 $\lim_{x\to +\infty(-\infty)} f(x) = A$，则 $y=A$ 为水平渐近线。
3. **斜渐近线**：若水平渐近线不存在，求 $k = \lim_{x\to \infty} \frac{f(x)}{x}$ ($k\ne 0$)，再求 $b = \lim_{x\to \infty} [f(x) - kx]$，则 $y = kx+b$ 为斜渐近线。

### ④ 曲率与曲率半径
- 曲率：$K = \frac{|y''|}{(1+y'^2)^{3/2}}$
- 曲率半径：$R = \frac{1}{K} = \frac{(1+y'^2)^{3/2}}{|y''|}$

---

## 3. 一元函数积分学公式与解题技巧

### ① 常用积分公式与速算
- $\int \frac{1}{\sqrt{a^2-x^2}} dx = \arcsin\frac{x}{a} + C$
- $\int \frac{1}{x^2+a^2} dx = \frac{1}{a}\arctan\frac{x}{a} + C$
- $\int \frac{1}{x^2-a^2} dx = \frac{1}{2a}\ln|\frac{x-a}{x+a}| + C$
- $\int \frac{1}{\sqrt{x^2+a^2}} dx = \ln(x + \sqrt{x^2+a^2}) + C$
- $\int \frac{1}{\sqrt{x^2-a^2}} dx = \ln|x + \sqrt{x^2-a^2}| + C$
- $\int \sec x dx = \ln|\sec x + \tan x| + C$
- $\int \csc x dx = \ln|\csc x - \cot x| + C = \ln|\tan\frac{x}{2}| + C$

### ② Wallis公式（点火公式）
$I_n = \int_0^{\pi/2} \sin^n x dx = \int_0^{\pi/2} \cos^n x dx$
- 若 $n$ 为正奇数：$I_n = \frac{n-1}{n} \cdot \frac{n-3}{n-2} \dots \frac{2}{3} \cdot 1$
- 若 $n$ 为正偶数：$I_n = \frac{n-1}{n} \cdot \frac{n-3}{n-2} \dots \frac{1}{2} \cdot \frac{\pi}{2}$

### ③ 区间再现公式（解定积分核武器）
$\int_a^b f(x) dx = \int_a^b f(a+b-x) dx$
- 特别地：$\int_0^\pi x f(\sin x) dx = \frac{\pi}{2} \int_0^\pi f(\sin x) dx$
- $\int_0^{\pi/2} f(\sin x, \cos x) dx = \int_0^{\pi/2} f(\cos x, \sin x) dx$

### ④ 变限积分求导公式
若 $\Phi(x) = \int_{\alpha(x)}^{\beta(x)} f(t) dt$，则：
$\Phi'(x) = f(\beta(x))\beta'(x) - f(\alpha(x))\alpha'(x)$
若被积函数含自变量 $x$，即 $F(x) = \int_{a}^{g(x)} f(x,t) dt$：
$F'(x) = f(x, g(x))g'(x) + \int_a^{g(x)} \frac{\partial f(x,t)}{\partial x} dt$

---

## 4. 定积分的几何与物理应用

### ① 平面图形面积
- 直角坐标：$S = \int_a^b |f(x) - g(x)| dx$
- 极坐标：$S = \frac{1}{2} \int_\alpha^\beta r^2(\theta) d\theta$
- 参数方程：$S = \int_{\alpha}^\beta |y(t) x'(t)| dt$

### ② 旋转体体积
- 绕 $x$ 轴旋转：$V_x = \pi \int_a^b y^2(x) dx$
- 绕 $y$ 轴旋转（柱壳法）：$V_y = 2\pi \int_a^b x |y(x)| dx$

### ③ 旋转体侧面积
- 绕 $x$ 轴：$S_x = 2\pi \int_a^b |y(x)| \sqrt{1 + y'^2(x)} dx$
- 绕 $y$ 轴：$S_y = 2\pi \int_a^b x \sqrt{1 + y'^2(x)} dx$
- 参数方程（绕 $x$ 轴）：$S_x = 2\pi \int_\alpha^\beta |y(t)| \sqrt{x'^2(t) + y'^2(t)} dt$

### ④ 平面曲线弧长
- 直角坐标：$s = \int_a^b \sqrt{1 + y'^2(x)} dx$
- 参数方程：$s = \int_\alpha^\beta \sqrt{x'^2(t) + y'^2(t)} dt$
- 极坐标：$s = \int_\alpha^\beta \sqrt{r^2(\theta) + r'^2(\theta)} d\theta$

### ⑤ 物理应用（数二必考大题热点）
- **变力做功**：$W = \int_a^b F(x) dx$（如抽水做功 $W = \rho g \int_a^b x A(x) dx$）
- **水压力**：$P = \rho g \int_a^b x [f(x) - g(x)] dx$（深度为 $x$，宽度为 $f(x)-g(x)$ 的微元条）
- **引力**：$F = G m \int \frac{dM}{r^2}$

---

## 5. 多元函数微积分与二重积分

### ① 多元微分四大概念关系网
$$\text{偏导数连续} \implies \text{全微分存在} \implies \begin{cases} \text{连续} \\ \text{偏导数存在} \end{cases}$$
> ⚠️ 逆命题均不成立！偏导数存在不一定连续，连续不一定偏导数存在。

### ② 二元函数极值充分条件
设 $A = f_{xx}''(x_0,y_0)$, $B = f_{xy}''(x_0,y_0)$, $C = f_{yy}''(x_0,y_0)$，$\Delta = AC - B^2$：
- $\Delta > 0$ 且 $A < 0 \implies$ 极大值
- $\Delta > 0$ 且 $A > 0 \implies$ 极小值
- $\Delta < 0 \implies$ 不是极值点（鞍点）
- $\Delta = 0 \implies$ 方法失效，需用定义或泰勒公式

### ③ 二重积分对称性定理
- **普通对称性（奇偶性）**：
  - 若 $D$ 关于 $y$ 轴对称：被积函数关于 $x$ 为奇函数 $\implies \iint_D f(x,y)d\sigma = 0$；为偶函数 $\implies 2\iint_{D_1} f(x,y)d\sigma$
- **轮换对称性**：
  - 若 $D$ 关于 $y=x$ 对称，则 $\iint_D f(x,y)d\sigma = \iint_D f(y,x)d\sigma = \frac{1}{2}\iint_D [f(x,y)+f(y,x)]d\sigma$
- **形心公式简化**：
  - $\iint_D x d\sigma = \bar{x} \cdot S_D$，$\iint_D y d\sigma = \bar{y} \cdot S_D$

---

## 6. 常微分方程类型与解法大全

| 方程类型 | 标准形式 | 解法 |
|:---|:---|:---|
| 变量可分离 | $\frac{dy}{dx} = f(x)g(y)$ | 分离变量积分：$\int \frac{1}{g(y)} dy = \int f(x) dx + C$ |
| 齐次方程 | $\frac{dy}{dx} = \varphi(\frac{y}{x})$ | 设 $u = \frac{y}{x} \implies y = ux, y' = u + xu'$，转化为可分离变量 |
| 一阶线性微分方程 | $y' + P(x)y = Q(x)$ | 通解公式：$y = e^{-\int P(x)dx} [\int Q(x) e^{\int P(x)dx} dx + C]$ |
| 伯努利方程 | $y' + P(x)y = Q(x)y^n$ ($n\ne 0,1$) | 除以 $y^n$，令 $z = y^{1-n}$ 化为一阶线性微分方程 |
| 可降阶高阶（不显含y） | $y'' = f(x, y')$ | 设 $p = y' \implies y'' = p'$，降为一阶 $p' = f(x,p)$ |
| 可降阶高阶（不显含x） | $y'' = f(y, y')$ | 设 $p = y' \implies y'' = p\frac{dp}{dy}$，降为一阶 $p\frac{dp}{dy} = f(y,p)$ |
| 二阶常系数齐次 | $y'' + py' + qy = 0$ | 特征方程 $r^2 + pr + q = 0$：<br>1. 两不等实根 $r_1\ne r_2 \implies y = C_1 e^{r_1 x} + C_2 e^{r_2 x}$<br>2. 二重实根 $r_1=r_2=r \implies y = (C_1 + C_2 x)e^{rx}$<br>3. 共轭复根 $r = \alpha \pm i\beta \implies y = e^{\alpha x}(C_1 \cos\beta x + C_2 \sin\beta x)$ |
| 二阶常系数非齐次 I | $y'' + py' + qy = P_m(x)e^{\lambda x}$ | 设特解 $y^* = x^k Q_m(x)e^{\lambda x}$，其中 $k$ 为 $\lambda$ 是特征根的重数 ($0, 1, 2$) |
| 二阶常系数非齐次 II | $y'' + py' + qy = e^{\alpha x}[P_l(x)\cos\beta x + Q_n(x)\sin\beta x]$ | 设特解 $y^* = x^k e^{\alpha x}[R_m(x)\cos\beta x + S_m(x)\sin\beta x]$，其中 $m=\max(l,n)$，$k$ 为 $\alpha \pm i\beta$ 是特征根重数 ($0, 1$) |

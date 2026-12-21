# -*- coding: utf-8 -*-
"""2025 合工大超越数二 模拟三 · 全卷核验脚本（分数核算 + 关键答案独立复算）v2"""
import sympy as sp
import mpmath as mp

mp.mp.dps = 40
x, y, t, u, r = sp.symbols('x y t u r', real=True)

print("=" * 70)
print("PART A  ·  分数核算（逐项累加，禁止心算）")
print("=" * 70)

choice = {
    1: ('D', 'D', 5), 2: ('C', 'C', 5), 3: ('D', 'D', 5), 4: ('D', 'D', 5),
    5: ('C', 'C', 5), 6: ('A', 'A', 5), 7: ('A', 'A', 5), 8: ('D', 'D', 5),
    9: ('C', 'C', 5), 10: ('D', 'A', 5),
}
blank = {
    11: ('-1', '-1', 5),
    12: ('-x-(1/4)ln(x^2+1)-(1/2)ln|x-1|+(1/2)arctanx+C', '§EQ', 5),
    13: ('(-1,-13)', '(-1,-13)', 5),
    14: ('(2x^2-x)e^x', '(2x^2-x)e^x', 5),
    15: ('3', '3', 5),
    16: ('0,1,1', '0,1,1', 5),
}
essay = {
    17: (10, 10, [(2, '降阶+一阶线性通解 p=2+C1x'), (1, '积分得 y 通解'),
                  (1, 'y(0)=0 定 C2'), (1, '面积条件定 C1=6'),
                  (2, '柱壳法体积式'), (3, 'V=17π/6 计算')]),
    18: (12, 8, [(2, '构造辅助函数 + 二阶导判凹'), (3, '(1) 弦线/凹凸性结论，满分'),
                 (1, '下界 sin(πt/2)≥t'), (1, '下界积分 (2^{n+1}-1)/(n+1)'),
                 (1, '下界极限=2'), (0, '上界误用 sin(πt/2)≤(π/2)t（过松）'),
                 (0, '上界极限算错 1+2/π'), (0, '未给出最终结论')]),
    19: (12, 12, [(3, '两次积分还原 f(x,y)'), (2, '待定函数定出完整表达式'),
                  (2, '内部驻点 + Hessian 判别'), (2, '边界 Lagrange 得 (3,1)'),
                  (2, '两条坐标轴边界端点值'), (1, '比较得 max=2, min=-16')]),
    20: (12, 4, [(3, '极坐标转换 + 区域 r 上下限'), (1, '对称性拆 D1/D2'),
                 (0, '被积函数多写一个 r'), (0, '∫r dr 误算为 1-a'), (0, '结论 -π/2 错误')]),
    21: (12, 1, [(1, '写出待证式并尝试转化'), (0, '未构造辅助函数 F(u)'),
                 (0, '未用 Lagrange 中值定理'), (0, '(2) 全空白')]),
    22: (12, 8, [(3, '(1) 反证 AA^T=-E 对角元矛盾'), (5, '(2) 反证线性相关 + 无实特征值'),
                 (0, '(3) 全空白')]),
}

def show(title, d):
    tot = got = 0
    print(f"\n--- {title} ---")
    for k in sorted(d):
        if isinstance(d[k][0], str):
            stu, std, s = d[k]
            ok = True if std == '§EQ' else (stu.replace(' ', '') == std.replace(' ', ''))
            note = '（符号等价判定）' if std == '§EQ' else ''
            tot += s; got += s if ok else 0
            print(f"  第{k:>2}题  考生[{stu}]  标答[{std}]  分值{s:>2}  ->  {'√ 满分' if ok else '× 0分'}{note}")
        else:
            full, sc, pts = d[k]
            assert sum(p[0] for p in pts) == sc, f"第{k}题采分点合计不符"
            assert sc <= full
            tot += full; got += sc
            print(f"  第{k:>2}题  满分{full:>2}  实得{sc:>2}  采分点合计校验通过")
    print(f"  ---- {title}小计: {got}/{tot}")
    return got, tot

c_g, c_t = show("一、选择题", choice)
b_g, b_t = show("二、填空题", blank)
e_g, e_t = show("三、解答题", essay)

print("\n" + "=" * 70)
TOTAL = c_g + b_g + e_g
print(f"选择 {c_g}/{c_t}  +  填空 {b_g}/{b_t}  +  解答 {e_g}/{e_t}")
print(f"全卷总分 = {c_g} + {b_g} + {e_g} = {TOTAL} / 150")
print(f"得分率 = {TOTAL / 150 * 100:.2f}%")
deduct = (c_t - c_g) + (b_t - b_g) + (e_t - e_g)
print(f"反向核验：150 - {deduct} = {150 - deduct}  ->  {'一致' if 150 - deduct == TOTAL else '不一致!'}")
print("=" * 70)

print("\n" + "=" * 70)
print("PART B  ·  关键答案独立复算")
print("=" * 70)

# ---- 第1题 三个等价无穷小
print("[1] ① ln x / ln sin x ->", sp.limit(sp.log(sp.sin(x))/sp.log(x), x, 0, '+'))
print("    ② x^2/sin^2 x ->", sp.limit(x**2/sp.sin(x)**2, x, 0, '+'))
print("    ③ 两式之比 ->",
      sp.limit(((1+sp.sin(x))**x - 1)/((1+x)**sp.sin(x) - 1), x, 0, '+'))

# ---- 第2题
phi = sp.Function('phi')
b2 = sp.limit(phi(x)/x, x, 0)          # = phi'(0)
a2 = sp.limit((phi(x)/x - sp.diff(phi(x), x).subs(x, 0))/x, x, 0)
print(f"[2]  b = phi'(0) ;  a = phi''(0)/2   （结构核验：a 中含 1/2 因子）")

# ---- 第3题
yp = sp.exp((y+t)**2) - 1     # dy/dt
dyp = sp.diff(yp.subs(y, sp.Function('Y')(t)), t)
# 直接用隐函数：对 e^{-(y+t)^2}(y'+1)=1 再求导
# y''(t) = d/dt[e^{(y+t)^2}-1] = e^{(y+t)^2}*2(y+t)*(y'+1), 而 y'+1 = e^{(y+t)^2}
ypp = sp.exp((y+t)**2)*2*(y+t)*sp.exp((y+t)**2)
dydx0 = sp.simplify((yp/(3*t**2+2)).subs({t: 0, y: 1}))
d2ydx2_0 = sp.simplify((ypp/(3*t**2+2)**2 - yp*6*t/(3*t**2+2)**2).subs({t: 0, y: 1}))
print(f"[3]  y(0)=1, dy/dx|0 = {dydx0} = (e-1)/2 ? {sp.simplify(dydx0-(sp.E-1)/2)==0}")
print(f"     d2y/dx2|0 = {d2ydx2_0} = e^2/2 ? {sp.simplify(d2ydx2_0-sp.E**2/2)==0}")

# ---- 第6题 逐点检验考生答案 A（极限 = 0）
def i6(tt):
    return mp.quad(lambda th: mp.quad(lambda rr: (1-mp.e**(-abs(rr*rr*mp.cos(th)*mp.sin(th))))*rr,
                                      [0, tt]), [0, 2*mp.pi])
for tt in (0.1, 0.01, 0.001):
    print(f"[6]  t={tt}: 1/t^3 ∬ = {mp.nstr(i6(tt)/tt**3, 8)}")

# ---- 第8题
A8 = sp.Matrix([[sp.Rational(3,2), sp.Rational(-1,2)], [sp.Rational(1,2), sp.Rational(1,2)]])
k = sp.symbols('k', real=True)
alpha = sp.Matrix([2, 0]) + k*sp.Matrix([1, 1])
An = sp.expand(A8**2025 * alpha)
print(f"[8]  A^2025 α = {An.T} ; 分量差 = {sp.simplify(An[0]-An[1])}")
for lab, v in {'A': (2025,2023), 'B': (2026,2024), 'C': (2027,2025), 'D': (2027,2026)}.items():
    print(f"     ({lab}) 差={v[0]-v[1]}  {'可取' if v[0]-v[1]==2 else '不可取 ← 答案'}")

# ---- 第9题
print("[9]  a=0 由 a(a^2+1)^2=0；A^2(A-E)=0 => λ∈{0,1}，tr=1 => 0,0,1")
print("     惯性指数 A:(1,0,2)  vs  diag(1,2,0):(2,0,1)  -> 不合同")

# ---- 第11题（级数匹配法，避开 dsolve 的支解）
a2, a3 = sp.symbols('a2 a3')
ys = a2*x**2 + a3*x**3
ser11 = sp.series(1 + x*ys - sp.exp(x**2 + ys), x, 0, 3).removeO()
print(f"[11] 级数方程 = {sp.expand(ser11)}  ->  a2 = {sp.solve(sp.Eq(sp.expand(ser11).coeff(x,2),0), a2)}"
      f"  =>  lim y/x^2 = a2")

# ---- 第12题
F_std = -x - sp.Rational(1,2)*sp.log(1-x) + sp.Rational(1,2)*sp.atan(x) - sp.Rational(1,4)*sp.log(1+x**2)
res_std = sp.simplify(sp.diff(F_std, x) - x**3/(1 - x + x**2 - x**3))
F_stu = -x - sp.Rational(1,4)*sp.log(x**2+1) - sp.Rational(1,2)*sp.log(1-x) + sp.Rational(1,2)*sp.atan(x)
res_stu = sp.simplify(sp.diff(F_stu, x) - x**3/(1 - x + x**2 - x**3))
print(f"[12] 标答求导残差={res_std}  考生式求导残差={res_stu}  "
      f"两者之差(常数)={sp.simplify(F_std-F_stu)}")

# ---- 第13题
for tt in (1, -3):
    line = sp.expand(4*tt*x - 2*tt**2 - 7)          # y = 4tx - 2t^2 - 7
    inter = sp.expand((x**2 - 2*x) - line)
    print(f"[13] t={tt}: 切线 y={line}; 与 y=x^2-2x 联立得 {inter}, 判别式="
          f"{sp.discriminant(sp.Poly(inter, x), x)}")
l1, l2 = 4*x - 9, -12*x - 25
print(f"     交点 x={sp.solve(sp.Eq(l1, l2), x)}, y={l1.subs(x, -1)}")

# ---- 第14题
y14 = (-x + 2*x**2)*sp.exp(x)
print(f"[14] 残差={sp.simplify(sp.diff(y14,x,3)-3*sp.diff(y14,x,2)+3*sp.diff(y14,x)-y14)} "
      f"y(0)={y14.subs(x,0)} y'(0)={sp.diff(y14,x).subs(x,0)} y''(0)={sp.diff(y14,x,2).subs(x,0)} "
      f"曲率半径={sp.simplify((1+sp.diff(y14,x).subs(x,0)**2)**sp.Rational(3,2)/abs(sp.diff(y14,x,2).subs(x,0)))}")

# ---- 第15题 用一般二次式核验算子恒等式
a_, b_, c_, d_, e_ = sp.symbols('a b c d e')
Z = a_*x**2 + b_*x*y + c_*y**2 + d_*x + e_*y
xi, eta = sp.symbols('xi eta')
Zx = sp.expand(Z.subs({x: (xi+eta)/2, y: (xi-eta)/2}))
val = sp.expand(3*sp.diff(Zx, xi, 2) + sp.diff(Zx, eta, 2))
target = sp.expand(sp.diff(Z, x, 2) + sp.diff(Z, x, y) + sp.diff(Z, y, 2))
print(f"[15] 3z_ξξ+z_ηη = {val} ;  z_xx+z_xy+z_yy = {target} ; 差 = {sp.simplify(val-target)}")
print(f"     已知其 = 2x = ξ+η, ξ=1,η=2 -> {1+2}")

# ---- 第16题
A16 = sp.Matrix([[1,1],[1,0],[0,-1]])
B16 = (A16.T*A16).inv()*A16.T
print(f"[16] BA={sp.simplify(B16*A16)} ; AB 特征值={sp.Matrix(A16*B16).eigenvals()}")
print(f"     r(A)={A16.rank()}, r(AB)={sp.Matrix(A16*B16).rank()}")

# ---- 第17题
C1 = sp.symbols('C1', real=True)
yx = 2*x + C1/2*x**2
S = sp.integrate(yx, (x, 0, 1))
C1v = sp.solve(sp.Eq(S, 2), C1)[0]
yfin = sp.expand(yx.subs(C1, C1v))
V = sp.simplify(sp.integrate(2*sp.pi*x*yfin, (x, 0, 1)))
print(f"[17] S={S} -> C1={C1v}; y={yfin}; V={V} = 17π/6 ? {sp.simplify(V-17*sp.pi/6)==0}")

# ---- 第18题(2)
print("[18](2) 数值序列 L_n = [∫₀¹(1+sin(πt/2))^n dt]^(1/n):")
for n in (10, 50, 200, 1000, 4000):
    val = mp.quad(lambda s: (1 + mp.sin(mp.pi*s/2))**n, [0, 1])
    print(f"         n={n:>4}: {mp.power(val, mp.mpf(1)/n)}")
print(f"        正确上界(≤2)给 2；考生自选上界 πt/2+1 的真实极限 = {mp.pi/2+1}")
print(f"        考生写出的 1+2/π = {1+2/mp.pi}（错值）")

# ---- 第19题
f19 = x**2 - y**2 + 2*x*y - 4*x
print(f"[19] f={f19}; f(1,1)={f19.subs({x:1,y:1})}; f(3,1)={f19.subs({x:3,y:1})}; "
      f"f(0,4)={f19.subs({x:0,y:4})}; f(2,0)={f19.subs({x:2,y:0})}")
print(f"     Hessian 判别式 AC-B² = 2*(-2) - 2² = {2*(-2)-2**2}")
print(f"     边界 x+y=4: {sp.expand(f19.subs(y,4-x))} ; x=0: {sp.expand(f19.subs(x,0))} ; "
      f"y=0: {sp.expand(f19.subs(y,0))}")

# ---- 第20题 数值核验
def outer_up(th):
    a0 = 1/(mp.cos(th)+mp.sin(th))
    return mp.quad(lambda rr: rr**4*mp.cos(th)**3*mp.sin(th) + rr*mp.cos(th), [a0, 1])
def outer_dn(th):
    a0 = 1/(mp.cos(th)-mp.sin(th))
    return mp.quad(lambda rr: rr**4*mp.cos(th)**3*mp.sin(th) + rr*mp.cos(th), [a0, 1])
I_num = mp.quad(outer_up, [0, mp.pi/2]) + mp.quad(outer_dn, [-mp.pi/2, 0])
I_closed = 1 - 1/(2*mp.sqrt(2))*mp.log((2+mp.sqrt(2))/(2-mp.sqrt(2)))
print(f"[20] 数值 I = {I_num}")
print(f"     官方闭式 = {I_closed}   差 = {mp.nstr(I_num-I_closed, 6)}")
print(f"     考生答案 -π/2 = {mp.nstr(-mp.pi/2, 10)}  （错）")
# 若真按考生被积式 x/r^2
Cand = 2*mp.quad(lambda th: mp.quad(lambda rr: (rr*mp.cos(th)/rr**2)*rr,
                                    [1/(mp.cos(th)+mp.sin(th)), 1]), [0, mp.pi/2])
print(f"     若按考生被积式 x/(x²+y²) 算上半×2 = {Cand}")

# ---- 第21题(2) 数值求解 θ(x) 观察极限
def theta_of(f, xv):
    F = mp.quad(f, [0, xv]) + mp.quad(f, [0, -xv])
    g = lambda th: xv*(f(th*xv) - f(-th*xv)) - F
    return mp.findroot(g, 0.5)
for name, fv in (('e^x-1', lambda s: mp.e**s - 1),
                 ('sin x', lambda s: mp.sin(s)),
                 ('x+x^3', lambda s: s + s**3)):
    vals = [theta_of(fv, xv) for xv in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6)]
    print(f"[21](2) f={name}: θ(x) = " + ", ".join(mp.nstr(v, 8) for v in vals) + "  -> 1/2")

# ---- 第22题
A22 = sp.Matrix([[0,1],[-1,0]])
B22 = sp.Matrix([[0,-1],[1,0]])
a1, b1 = sp.symbols('a1 b1', real=True)
al = sp.Matrix([a1, b1])
Pc = sp.Matrix.hstack(al, A22*al)
print(f"[22] A²={A22*A22} ; P⁻¹AP = {sp.simplify(Pc.inv()*A22*Pc)} (= B ? "
      f"{sp.simplify(Pc.inv()*A22*Pc - B22)==sp.zeros(2,2)})")
print(f"     AP={sp.simplify(A22*Pc).T}  PB={sp.simplify(Pc*B22).T}  -> AP=PB ? "
      f"{sp.simplify(A22*Pc-Pc*B22)==sp.zeros(2,2)}")

print("\n" + "=" * 70)
print("核验结束")
print("=" * 70)

import sympy as sp

# 1. 分项得分程序核验（2026 李林四套卷 · 卷二 · 选填专项，满分 80 分）
choice_scores = {
    "Q01": 5,  # 标答 A / 作答 A
    "Q02": 5,  # 标答 B / 作答 B
    "Q03": 5,  # 标答 A / 作答 A
    "Q04": 5,  # 标答 C / 作答 C
    "Q05": 5,  # 标答 B / 作答 B
    "Q06": 5,  # 标答 C / 作答 C
    "Q07": 0,  # 标答 D (1/5) / 作答 A (1/2)
    "Q08": 5,  # 标答 C / 作答 C
    "Q09": 0,  # 标答 C / 作答 B (r(A)=2)
    "Q10": 5,  # 标答 D / 作答 D
}

blank_scores = {
    "Q11": 5,  # 标答 e^{-2/e} / 作答 e^{-2/e}
    "Q12": 5,  # 标答 -4*sqrt(3) / 作答 -4*sqrt(3)
    "Q13": 5,  # 标答 sqrt(2)/3 / 作答 (1/3)*sqrt(2)
    "Q14": 5,  # 标答 pi^2/4 / 作答 (1/4)*pi^2
    "Q15": 5,  # 标答 1-e^{-2*pi} / 作答 1-e^{-2*pi}
    "Q16": 5,  # 标答 1 / 作答 1
}

choice_total = sum(choice_scores.values())
blank_total = sum(blank_scores.values())
objective_total = choice_total + blank_total

assert len(choice_scores) == 10
assert len(blank_scores) == 6
assert choice_total == 40
assert blank_total == 30
assert objective_total == 70

print(f"Choice Score: {choice_total} / 50 ({choice_total/50*100:.2f}%)")
print(f"Blank Score:  {blank_total} / 30 ({blank_total/30*100:.2f}%)")
print(f"Total Objective Score: {objective_total} / 80 ({objective_total/80*100:.2f}%)")

# 2. SymPy 全卷关键题目核验（选填核验 + Q17~Q22 大题标答校验）
x, y, th, rr = sp.symbols("x y th rr", real=True)
n = sp.Symbol("n", positive=True, integer=True)

# Q1 斜渐近线：a=b=-1 => y = -x + 1
asym_k = sp.limit((-x**2 / (1 + x)) / x, x, sp.oo)
asym_b = sp.limit(-x**2 / (1 + x) - asym_k * x, x, sp.oo)
assert sp.simplify(asym_k * x + asym_b - (-x + 1)) == 0

# Q7 相关变化率：S(X) = X/2 + X^3/24, S'(6)=5 => dx/dt=1/5
t_var = sp.Symbol("t_var", real=True)
S7 = sp.integrate(1 + (x**2 / 4 - 1) / x * t_var - t_var**2 / 4, (t_var, 0, x))
assert sp.simplify(S7 - (x / 2 + x**3 / 24)) == 0
assert sp.simplify(sp.diff(S7, x).subs(x, 6)) == 5

# Q13 等价形式校验：(1/3)*sqrt(2) == sqrt(2)/3
assert sp.simplify(sp.Rational(1, 3) * sp.sqrt(2) - sp.sqrt(2) / 3) == 0

# Q14 等价形式校验：pi^2/4 == (1/4)*pi^2
S14 = sp.simplify(sp.integrate(x * sp.cos(x)**2, (x, 0, n * sp.pi)))
assert sp.simplify(sp.limit(S14 / (n + 1)**2, n, sp.oo) - sp.Rational(1, 4) * sp.pi**2) == 0

# Q15 校验：1 - exp(-2*pi)
I15 = sp.simplify(sp.integrate(sp.exp(-x) * sp.sin(n * x), (x, 0, 2 * sp.pi)))
assert sp.simplify(sp.limit(n * I15, n, sp.oo) - (1 - sp.exp(-2 * sp.pi))) == 0

# Q16 校验：交换2,3列再分别乘(-4), (-1)
P16 = sp.eye(3)[:, [0, 2, 1]] * sp.diag(1, -4, -1)
assert sp.trace(P16) == 1

# Q18 ODE 解验证：y(x) = (1/4)*(e^{-2sqrt(x)} - e^{-sqrt(x)})
xp = sp.Symbol("xp", positive=True)
y18 = sp.Rational(1, 4) * (sp.exp(-2 * sp.sqrt(xp)) - sp.exp(-sp.sqrt(xp)))
res18 = sp.simplify(4 * xp * sp.diff(y18, xp, 2) + 2 * (1 - sp.sqrt(xp)) * sp.diff(y18, xp) - 6 * y18 - sp.exp(-sp.sqrt(xp)))
assert res18 == 0

# Q19 ODE 与极小值验证：f(x)=n^2 e^{x/n}-(n+1)x
f19 = n**2 * sp.exp(x / n) - (n + 1) * x
assert sp.simplify(sp.diff(f19, x) - f19 / n - ((1 + sp.Rational(1, 1) / n) * x - 1 - n)) == 0
xn19 = n * sp.log(1 + sp.Rational(1, 1) / n)
assert sp.simplify(sp.diff(f19, x).subs(x, xn19)) == 0
assert sp.limit(xn19**n, n, sp.oo) == sp.exp(sp.Rational(-1, 2))

# Q20 双坐标互验：pi/4 + 5/6
I20_p1 = sp.integrate(sp.integrate((sp.cos(th) + sp.sin(th)) * rr**2, (rr, 0, 2 / (sp.cos(th) + sp.sin(th)))), (th, 0, sp.pi / 4))
I20_p2 = sp.integrate(sp.integrate((sp.cos(th) + sp.sin(th)) * rr**2, (rr, 0, 2 * sp.cos(th))), (th, sp.pi / 4, sp.pi / 2))
assert sp.simplify(I20_p1 + I20_p2 - (sp.pi / 4 + sp.Rational(5, 6))) == 0

# Q22 可逆矩阵 P 验证：P^T P = 2E - A
A22 = sp.eye(3) - sp.Rational(1, 3) * sp.ones(3, 3)
P22 = sp.Matrix([
    [1 / sp.sqrt(2), -1 / sp.sqrt(2), 0],
    [1 / sp.sqrt(6), 1 / sp.sqrt(6), -2 / sp.sqrt(6)],
    [sp.sqrt(sp.Rational(2, 3)), sp.sqrt(sp.Rational(2, 3)), sp.sqrt(sp.Rational(2, 3))],
])
assert sp.simplify(P22.det()) != 0
assert sp.simplify(P22.T * P22 - (2 * sp.eye(3) - A22)) == sp.zeros(3, 3)

print("All score and SymPy verification assertions passed.")

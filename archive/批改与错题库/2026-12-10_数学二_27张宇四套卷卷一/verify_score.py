import sympy as sp

# 1. 分项得分程序核验（2027 张宇四套卷 · 卷一 · 选填专项，满分 80 分）
choice_scores = {
    "Q01": 5,  # 标答 A / 作答 A
    "Q02": 5,  # 标答 B / 作答 B
    "Q03": 5,  # 标答 B / 作答 B
    "Q04": 5,  # 标答 D / 作答 D
    "Q05": 5,  # 标答 C / 作答 C
    "Q06": 5,  # 标答 A / 作答 A
    "Q07": 5,  # 标答 D / 作答 D
    "Q08": 5,  # 标答 C / 作答 C
    "Q09": 5,  # 标答 B / 作答 B
    "Q10": 5,  # 标答 C / 作答 C
}

blank_scores = {
    "Q11": 5,  # 标答 y = x - 1 / 作答 y = x - 1
    "Q12": 5,  # 标答 1/6 / 作答 1/6
    "Q13": 0,  # 标答 2 - ln(2) - pi/2 / 作答 -8ln65 + 7ln50 - 2arctan8 + 2arctan7 + 2
    "Q14": 0,  # 标答 2xy + z / 作答 未消元未最简分式 ((2x^2y+xz)f1'+(2xy^2+yz)f2')/(xf1'+yf2')
    "Q15": 0,  # 标答 ln((e^x+e^{-x})/3) / 作答 ln(2/3) - ln(cos x)
    "Q16": 0,  # 标答 3 / 作答 2
}

choice_total = sum(choice_scores.values())
blank_total = sum(blank_scores.values())
objective_total = choice_total + blank_total

assert len(choice_scores) == 10
assert len(blank_scores) == 6
assert choice_total == 50
assert blank_total == 10
assert objective_total == 60

print(f"Choice Score: {choice_total} / 50 ({choice_total/50*100:.2f}%)")
print(f"Blank Score:  {blank_total} / 30 ({blank_total/30*100:.2f}%)")
print(f"Total Objective Score: {objective_total} / 80 ({objective_total/80*100:.2f}%)")

# 2. SymPy 全卷关键题目核验（选填 + Q17~Q22 解答大题）
x, y, z, t, a, b = sp.symbols("x y z t a b", real=True)

# Q1: g(x) = (1 + x + x^2/2)*exp(-x) 单调递减
g1 = (1 + x + x**2 / 2) * sp.exp(-x)
assert sp.simplify(sp.diff(g1, x) + x**2 / 2 * sp.exp(-x)) == 0

# Q7: 等腰梯形水压力
assert sp.simplify(sp.integrate(y * (a + y), (y, 0, a)) - sp.Rational(5, 6) * a**3) == 0

# Q10: AB 特征值 9, 9, 0 且 rank(9E - AB) = 1 => BA = 9E_2 => 正负惯性指数 (2, 0)
AB10 = sp.Matrix([[8, 0, -4], [-sp.Rational(3, 2), 9, -6], [-2, 0, 1]])
assert sp.factor(AB10.charpoly().as_expr()) == sp.Symbol("lambda") * (sp.Symbol("lambda") - 9)**2
assert (9 * sp.eye(3) - AB10).rank() == 1

# Q11: 隐函数斜渐近线 y = x - 1
assert sp.limit(sp.cbrt(x**3 - 3 * x**2) - x, x, sp.oo) == -1

# Q12: [-1, 1] 上 x*ln(1+e^x) 平均值 = 1/6
f12_odd_part_diff = sp.simplify(x * sp.log(1 + sp.exp(x)) + (-x) * sp.log(1 + sp.exp(-x)) - x**2)
assert f12_odd_part_diff == 0
assert sp.Rational(1, 2) * sp.integrate(x**2, (x, 0, 1)) == sp.Rational(1, 6)

# Q13: -int_0^1 ln(1+x^2) dx = 2 - ln 2 - pi/2
assert sp.simplify(-sp.integrate(sp.log(1 + x**2), (x, 0, 1)) - (2 - sp.log(2) - sp.pi / 2)) == 0

# Q14: 隐函数化简得 2xy + z
f1p, f2p = sp.symbols("f1p f2p")
expr14 = ((2 * x**2 * y + x * z) * f1p + (2 * x * y**2 + y * z) * f2p) / (x * f1p + y * f2p)
assert sp.simplify(expr14 - (2 * x * y + z)) == 0

# Q15: y'' + (y')^2 = 1, y(0) = ln(2/3), y'(0) = 0
y15 = sp.log((sp.exp(x) + sp.exp(-x)) / 3)
assert sp.simplify(sp.diff(y15, x, 2) + sp.diff(y15, x)**2 - 1) == 0
assert sp.simplify(y15.subs(x, 0) - sp.log(sp.Rational(2, 3))) == 0
assert sp.diff(y15, x).subs(x, 0) == 0

# Q16: 特征值 0, 2, -2 => tr(A^3 + E) = 3
assert sp.trace(sp.diag(0, 2, -2)**3 + sp.eye(3)) == 3

# Q17: f(x,y) = x^2 + y^4 - 2*x^2*y 驻点与 Hessian
f17 = x**2 + y**4 - 2 * x**2 * y
pts17 = sp.solve([sp.diff(f17, x), sp.diff(f17, y)], [x, y])
assert set(pts17) == {(0, 0), (sp.Rational(1, 2), sp.Rational(1, 2)), (-sp.Rational(1, 2), sp.Rational(1, 2))}

# Q18: D=[0,2]^2 上 sgn(xy-1) + sin(x-y) 积分 = 2 - 4ln2
area_minus = 1 + sp.integrate(1 / x, (x, sp.Rational(1, 2), 2))
assert sp.simplify(4 - 2 * area_minus - (2 - 4 * sp.log(2))) == 0

# Q19: 绕 x 轴体积 pi*(e^4 - 3)/6；绕 x=2 体积 pi*(5*e^2/3 - 6)
Vx = sp.pi * sp.integrate(sp.exp(2 * x), (x, 0, 2)) - sp.pi * sp.integrate((sp.exp(2) * (x - 1))**2, (x, 1, 2))
assert sp.simplify(Vx - sp.pi * (sp.exp(4) - 3) / 6) == 0
Vx2_shell = 2 * sp.pi * sp.integrate((2 - x) * sp.exp(x), (x, 0, 2)) - 2 * sp.pi * sp.integrate((2 - x) * sp.exp(2) * (x - 1), (x, 1, 2))
Vx2_washer = sp.pi * (4 + sp.integrate((2 - sp.log(y))**2, (y, 1, sp.exp(2))) - sp.integrate((1 - y / sp.exp(2))**2, (y, 0, sp.exp(2))))
assert sp.simplify(Vx2_shell - sp.pi * (sp.Rational(5, 3) * sp.exp(2) - 6)) == 0
assert sp.simplify(Vx2_shell - Vx2_washer) == 0

# Q22: a=6 且通解检验
A22 = sp.Matrix([[0, -2, 4], [-2, 0, 4], [-2, -2, 6]])
assert sp.factor(A22.charpoly().as_expr()) == (sp.Symbol("lambda") - 2)**3
assert (A22 - 2 * sp.eye(3))**2 == sp.zeros(3, 3)
k, k1, k2 = sp.symbols("k k1 k2")
alpha22 = k1 * sp.Matrix([-1, 1, 0]) + k2 * sp.Matrix([2, 0, 1]) + sp.Matrix([-k / 2, 0, 0])
beta22 = k * sp.Matrix([1, 1, 1])
assert sp.simplify(A22 * alpha22 - (2 * alpha22 + beta22)) == sp.zeros(3, 1)
assert sp.simplify(A22**2 * alpha22 - 4 * (alpha22 + beta22)) == sp.zeros(3, 1)

print("All score and SymPy verification assertions passed.")

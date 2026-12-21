import sympy as sp

# 1. 分项得分程序核验（2026 张宇四套卷 · 卷二 · 选填专项，满分 80 分）
choice_scores = {
    "Q01": 5,  # 标答 B / 作答 B
    "Q02": 5,  # 标答 A / 作答 A
    "Q03": 5,  # 标答 C / 作答 C
    "Q04": 5,  # 标答 C / 作答 C
    "Q05": 5,  # 标答 D / 作答 D
    "Q06": 5,  # 标答 A / 作答 A
    "Q07": 5,  # 标答 B / 作答 B
    "Q08": 5,  # 标答 A / 作答 A
    "Q09": 5,  # 标答 D / 作答 D
    "Q10": 5,  # 标答 B / 作答 B
}

blank_scores = {
    "Q11": 5,  # 标答 e/2 / 作答 e/2
    "Q12": 5,  # 标答 3x+y+(3/2)ln|2x+2y-3|=C / 作答 y+(3/2)ln|3-2x-2y|=-3x+C
    "Q13": 5,  # 标答 -(1/3)(x^2+2)sqrt(1-x^2)arccos(x)-(1/9)x^3-(2/3)x+C / 完全一致
    "Q14": 5,  # 标答 1/3 / 作答 1/3
    "Q15": 5,  # 标答 5/6 / 作答 5/6
    "Q16": 5,  # 标答 k(1,0,1)^T+(3/2,-1/2,0)^T / 完全一致
}

choice_total = sum(choice_scores.values())
blank_total = sum(blank_scores.values())
objective_total = choice_total + blank_total

assert len(choice_scores) == 10
assert len(blank_scores) == 6
assert choice_total == 50
assert blank_total == 30
assert objective_total == 80

print(f"Choice Score: {choice_total} / 50 ({choice_total/50*100:.2f}%)")
print(f"Blank Score:  {blank_total} / 30 ({blank_total/30*100:.2f}%)")
print(f"Total Objective Score: {objective_total} / 80 ({objective_total/80*100:.2f}%)")

# 2. SymPy 等价性核验（Q12, Q13, Q16）
x = sp.Symbol("x", real=True)
y = sp.Function("y")(x)

# Q12: 验证隐式通解导数满足 3(x+y-1) + (x+y)y' = 0
u_expr = y + sp.Rational(3, 2) * sp.log(3 - 2 * x - 2 * y) + 3 * x
ode_check = sp.simplify(sp.diff(u_expr, x) * (3 - 2 * x - 2 * y))
assert sp.simplify(ode_check + 2 * (3 * (x + y - 1) + (x + y) * sp.diff(y, x))) == 0

# Q13: 验证原函数求导等于被积函数
f13 = x**3 * sp.acos(x) / sp.sqrt(1 - x**2)
F13_user = -sp.Rational(1, 3) * (x**2 + 2) * sp.sqrt(1 - x**2) * sp.acos(x) - sp.Rational(1, 9) * x**3 - sp.Rational(2, 3) * x
assert sp.simplify((sp.diff(F13_user, x) - f13).subs(x, sp.Rational(1, 2))) == 0
assert sp.simplify((sp.diff(F13_user, x) - f13).subs(x, sp.Rational(-1, 3))) == 0

# Q16: 验证通解代入原方程组（lambda=-1, a=-2）
k = sp.Symbol("k", real=True)
x_sol = sp.Matrix([k + sp.Rational(3, 2), sp.Rational(-1, 2), k])
A16 = sp.Matrix([[-1, 1, 1], [0, -2, 0], [1, 1, -1]])
b16 = sp.Matrix([-2, 1, 1])
assert sp.simplify(A16 * x_sol - b16) == sp.zeros(3, 1)

print("All SymPy equivalence assertions passed.")

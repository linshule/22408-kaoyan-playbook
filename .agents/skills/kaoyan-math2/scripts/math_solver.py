# -*- coding: utf-8 -*-
"""
考研数学二 符号计算与步骤核验引擎 (基于 SymPy)
提供：极限计算、泰勒展开、导数/偏导、定积分/二重积分、微分方程求解、矩阵与二次型验算。
"""
import sys
import argparse

def get_sympy():
    try:
        import sympy as sp
        return sp
    except ImportError:
        print("[ERROR] SymPy 未安装，请执行: py -3.11 -m pip install sympy")
        sys.exit(1)

def calc_limit(expr_str, var_str="x", point_str="0", dir_str="+-"):
    sp = get_sympy()
    x = sp.Symbol(var_str)
    try:
        expr = sp.sympify(expr_str)
        point = sp.sympify(point_str)
        if dir_str == "+":
            res = sp.limit(expr, x, point, dir="+")
        elif dir_str == "-":
            res = sp.limit(expr, x, point, dir="-")
        else:
            res = sp.limit(expr, x, point)
        print(f"[*] 极限: lim_{{{var_str} -> {point_str}}} ({expr}) = {res}")
        return res
    except Exception as e:
        print(f"[ERROR] 极限计算失败: {e}")

def calc_taylor(expr_str, var_str="x", point_str="0", order=4):
    sp = get_sympy()
    x = sp.Symbol(var_str)
    try:
        expr = sp.sympify(expr_str)
        point = sp.sympify(point_str)
        series = sp.series(expr, x, point, n=order)
        print(f"[*] 泰勒展开 ({var_str} -> {point_str}, 展开到 {order} 阶):")
        print(f"    {expr} = {series}")
        return series
    except Exception as e:
        print(f"[ERROR] 泰勒展开失败: {e}")

def calc_diff(expr_str, var_str="x", order=1):
    sp = get_sympy()
    x = sp.Symbol(var_str)
    try:
        expr = sp.sympify(expr_str)
        res = sp.diff(expr, x, order)
        print(f"[*] 求导 d^{order}/d{var_str}^{order} ({expr}) = {res}")
        print(f"    化简后: {sp.simplify(res)}")
        return res
    except Exception as e:
        print(f"[ERROR] 求导计算失败: {e}")

def calc_integrate(expr_str, var_str="x", lower=None, upper=None):
    sp = get_sympy()
    x = sp.Symbol(var_str)
    try:
        expr = sp.sympify(expr_str)
        if lower is not None and upper is not None:
            a = sp.sympify(lower)
            b = sp.sympify(upper)
            res = sp.integrate(expr, (x, a, b))
            print(f"[*] 定积分: \\int_{{{a}}}^{{{b}}} ({expr}) d{var_str} = {res}")
            print(f"    数值近似: {float(res.evalf()) if res.is_number else '非纯数值'}")
        else:
            res = sp.integrate(expr, x)
            print(f"[*] 不定积分: \\int ({expr}) d{var_str} = {res} + C")
        return res
    except Exception as e:
        print(f"[ERROR] 积分计算失败: {e}")

def solve_ode(eq_str, func_str="y", var_str="x"):
    sp = get_sympy()
    x = sp.Symbol(var_str)
    y = sp.Function(func_str)(x)
    try:
        # 支持把 y', y'' 转成 sympy 导数
        # 用户输入如: "y.diff(x,2) + 2*y.diff(x) + y - exp(x)"
        local_dict = {func_str: y, var_str: x}
        eq = sp.sympify(eq_str, locals=local_dict)
        res = sp.dsolve(eq, y)
        print(f"[*] 微分方程 {eq} = 0 的通解为:")
        print(f"    {res}")
        return res
    except Exception as e:
        print(f"[ERROR] 微分方程求解失败: {e}")

def calc_matrix(mat_list_str):
    sp = get_sympy()
    try:
        # 输入格式如 "[[1, 2], [3, 4]]"
        import ast
        data = ast.literal_eval(mat_list_str)
        M = sp.Matrix(data)
        print(f"[*] 矩阵 M ({M.rows}x{M.cols}):")
        sp.pprint(M)
        print(f"    行列式 det(M) = {M.det() if M.is_square else '非方阵'}")
        print(f"    秩 rank(M) = {M.rank()}")
        if M.is_square:
            print(f"    迹 trace(M) = {M.trace()}")
            print(f"    特征值与重数: {M.eigenvals()}")
            try:
                P, D = M.diagonalize()
                print("    可对角化! 相似对角阵 D =")
                sp.pprint(D)
                print("    可逆变换阵 P =")
                sp.pprint(P)
            except Exception:
                print("    不可相似对角化")
            if M.is_symmetric():
                print(f"    实对称矩阵: 正定判定 -> {M.is_positive_definite}")
        return M
    except Exception as e:
        print(f"[ERROR] 矩阵运算失败: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="考研数学二符号计算辅助工具")
    subparsers = parser.add_subparsers(dest="cmd", help="子命令")
    
    p_lim = subparsers.add_parser("limit", help="计算极限")
    p_lim.add_argument("expr", help="表达式，如 '(sin(x)-x)/x**3'")
    p_lim.add_argument("-x", "--var", default="x", help="自变量")
    p_lim.add_argument("-p", "--point", default="0", help="趋向点")
    p_lim.add_argument("-d", "--dir", default="+-", help="方向 (+, -, +-)")
    
    p_tay = subparsers.add_parser("taylor", help="泰勒展开")
    p_tay.add_argument("expr", help="表达式，如 'cos(x)'")
    p_tay.add_argument("-x", "--var", default="x", help="自变量")
    p_tay.add_argument("-p", "--point", default="0", help="展开点")
    p_tay.add_argument("-n", "--order", type=int, default=5, help="展开阶数")
    
    p_diff = subparsers.add_parser("diff", help="求导")
    p_diff.add_argument("expr", help="表达式，如 'log(x + sqrt(1+x**2))'")
    p_diff.add_argument("-x", "--var", default="x", help="自变量")
    p_diff.add_argument("-n", "--order", type=int, default=1, help="求导阶数")
    
    p_int = subparsers.add_parser("int", help="积分")
    p_int.add_argument("expr", help="被积函数，如 'x / (1 + x**2)'")
    p_int.add_argument("-x", "--var", default="x", help="积分变量")
    p_int.add_argument("-a", "--lower", default=None, help="下限")
    p_int.add_argument("-b", "--upper", default=None, help="上限")
    
    p_ode = subparsers.add_parser("ode", help="微分方程")
    p_ode.add_argument("eq", help="方程表达式（右端项移到左侧），如 'y.diff(x,2) - 3*y.diff(x) + 2*y - exp(x)'")
    
    p_mat = subparsers.add_parser("matrix", help="矩阵计算")
    p_mat.add_argument("matrix", help="嵌套列表字符串，如 '[[1,2],[2,1]]'")
    
    args = parser.parse_args()
    if args.cmd == "limit":
        calc_limit(args.expr, args.var, args.point, args.dir)
    elif args.cmd == "taylor":
        calc_taylor(args.expr, args.var, args.point, args.order)
    elif args.cmd == "diff":
        calc_diff(args.expr, args.var, args.order)
    elif args.cmd == "int":
        calc_integrate(args.expr, args.var, args.lower, args.upper)
    elif args.cmd == "ode":
        solve_ode(args.eq)
    elif args.cmd == "matrix":
        calc_matrix(args.matrix)
    else:
        parser.print_help()

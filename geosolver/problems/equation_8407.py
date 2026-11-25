"""
Skanavi 8.407 - a trigonometric equation with two infinite series.

    (1 + tan x + tan^2 x + ...) / (1 - tan x + ... + (-1)^n tan^n x + ...)
        = 1 + sin 2x,          |tan x| < 1

Solver's answer:  x = pi*k,  k in Z.

Verification mode: equation. The identity steps are proven symbolically; the
solution set is then confirmed by substituting it back into the ORIGINAL
equation and densely scanning the domain for any root outside the family. For an
equation the problem statement is its own oracle - no separate figure needed.
"""

import math

import sympy as sp

from geosolver.core import Problem, Step

x = sp.symbols("x", real=True)
t = sp.tan(x)
S = sp.sin(x) + sp.cos(x)          # cos x + sin x
D = sp.cos(x) - sp.sin(x)          # cos x - sin x
ratio_trig = (sp.cos(x) + sp.sin(x)) / (sp.cos(x) - sp.sin(x))
rhs_sq = (sp.sin(x) + sp.cos(x))**2


def construct():
    # symbolic expressions the identity steps refer to
    return dict(x=x, t=t, S=S, D=D, ratio_trig=ratio_trig, rhs_sq=rhs_sq)


plan = [
    Step(
        text="Both sides are geometric series. With |tan x| < 1 they converge: the "
             "top sums to 1/(1-tan x), the bottom to 1/(1+tan x). Their ratio is "
             "(1+tan x)/(1-tan x), which equals (cos x + sin x)/(cos x - sin x).",
        claim="collapsed left side = (cos x + sin x)/(cos x - sin x)",
        check=lambda c: ((1 + sp.tan(x)) / (1 - sp.tan(x)), c["ratio_trig"]),
    ),
    Step(
        text="The right side factors: 1 + sin 2x = (sin x + cos x)^2.",
        claim="1 + sin 2x = (sin x + cos x)^2",
        check=lambda c: (1 + sp.sin(2*x), c["rhs_sq"]),
    ),
    Step(
        text="Write S = sin x + cos x and D = cos x - sin x. The equation S/D = S^2 "
             "factors as S*(1 - S*D)/D = 0, and S*D = cos 2x.",
        claim="S*D = cos 2x, and S/D - S^2 = S*(1 - S*D)/D",
        check=lambda c: [
            (c["S"] * c["D"], sp.cos(2*x)),
            (c["ratio_trig"] - c["rhs_sq"],
             c["S"] * (1 - c["S"] * c["D"]) / c["D"]),
        ],
    ),
    Step(
        text="S = 0 means tan x = -1, i.e. |tan x| = 1, which the condition "
             "|tan x| < 1 forbids - so that branch is empty. The only branch is "
             "S*D = 1, i.e. cos 2x = 1, giving x = pi*k.",
        claim="solutions are exactly x = pi*k",
        check=None,          # confirmed by substitution + domain scan
    ),
]


def lhs_num(xv):
    tt = math.tan(xv)
    return (1 + tt) / (1 - tt)     # convergent value of the series ratio


def rhs_num(xv):
    return 1 + math.sin(2 * xv)


def valid(xv):
    # series converge only for |tan x| < 1; guard away from the boundary/poles
    c = math.cos(xv)
    if abs(c) < 1e-6:
        return False
    return abs(math.tan(xv)) < 0.999


def is_solution(xv):
    k = round(xv / math.pi)
    return abs(xv - k * math.pi) < 0.1


def solution_points():
    return [k * math.pi for k in range(-3, 4)]


problem = Problem(
    pid="equation_8407",
    source="Skanavi 8.407",
    statement_ru="(1 + tg x + tg² x + …)/(1 − tg x + … + (−1)ⁿ tgⁿ x + …) = "
                 "1 + sin 2x,  |tg x| < 1.",
    statement_en="(1 + tan x + tan²x + …)/(1 − tan x + … + (−1)ⁿ tanⁿx + …) = "
                 "1 + sin 2x,  with |tan x| < 1.",
    symbols=[x],
    answer=sp.pi * sp.symbols("k", integer=True),  # family, shown via answer_display
    plan=plan,
    mode="equation",
    construct=construct,
    true_answer=lambda c: None,
    lhs_num=lhs_num,
    rhs_num=rhs_num,
    valid=valid,
    is_solution=is_solution,
    solution_points=solution_points,
    scan_range=(-3 * math.pi, 3 * math.pi, 300000),
    answer_display="x = πk,  k ∈ ℤ",
)

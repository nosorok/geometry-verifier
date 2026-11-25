"""
Skanavi 12.434 - volume of a right prism on a parallelogram base.

Given: the base is a parallelogram with acute angle alpha; the prism's space
diagonals make angles beta and gamma (beta < gamma) with the base; height H.
Find the volume.

Solver's answer:  V = H^3 * sin(gamma+beta) * sin(gamma-beta) * tan(alpha)
                      / (4 * sin(beta)^2 * sin(gamma)^2)

Verification mode: numeric sampling. We build a real prism from free parameters
(a, b, alpha, H), derive the true diagonal angles and the true volume from first
principles (never from the answer formula), and confirm every claim.
"""

import math
import random

import sympy as sp

from geosolver.core import Problem, Step

# answer symbols
alpha, beta, gamma, H = sp.symbols("alpha beta gamma H", positive=True)

answer = H**3 * sp.sin(gamma + beta) * sp.sin(gamma - beta) * sp.tan(alpha) \
    / (4 * sp.sin(beta)**2 * sp.sin(gamma)**2)

# book's printed answer (revealed after solving) - same expression
known_answer = H**3 * sp.sin(gamma + beta) * sp.sin(gamma - beta) * sp.tan(alpha) \
    / (4 * sp.sin(beta)**2 * sp.sin(gamma)**2)


def sampler():
    return dict(
        a=random.uniform(2.0, 6.0),
        b=random.uniform(2.0, 6.0),
        alpha=math.radians(random.uniform(20.0, 80.0)),
        H=random.uniform(2.0, 6.0),
    )


def construct(a, b, alpha, H):
    """First-principles geometry of the prism. No solution formula used."""
    ca = math.cos(alpha)
    # parallelogram diagonals (law of cosines); d_long uses +, d_short uses -
    d_long = math.sqrt(a*a + b*b + 2*a*b*ca)
    d_short = math.sqrt(a*a + b*b - 2*a*b*ca)
    # space-diagonal angle with the base: tan(angle) = H / (base diagonal).
    # longer diagonal -> smaller angle -> beta ; shorter -> larger angle -> gamma
    beta_v = math.atan2(H, d_long)
    gamma_v = math.atan2(H, d_short)
    base_area = a * b * math.sin(alpha)
    volume_true = base_area * H
    return dict(
        a=a, b=b, alpha=alpha, H=H,
        d_long=d_long, d_short=d_short,
        beta=beta_v, gamma=gamma_v,
        base_area=base_area, volume_true=volume_true,
    )


def _cot(x):
    return 1.0 / math.tan(x)


plan = [
    Step(
        text="Set up the solid. A right prism on a parallelogram base; the two "
             "space diagonals make angles beta and gamma with the floor, beta the "
             "smaller. Each space diagonal, its shadow on the floor, and the "
             "height form a right triangle.",
        claim="beta < gamma (beta sits over the longer base diagonal)",
        check=lambda c: [(1.0 if c["beta"] < c["gamma"] else 0.0, 1.0),
                         (1.0 if c["d_long"] >= c["d_short"] else 0.0, 1.0)],
    ),
    Step(
        text="Turn each angle into a base diagonal: long = H*cot(beta), "
             "short = H*cot(gamma).",
        claim="d_long = H*cot(beta) and d_short = H*cot(gamma)",
        check=lambda c: [(c["d_long"], c["H"] * _cot(c["beta"])),
                         (c["d_short"], c["H"] * _cot(c["gamma"]))],
    ),
    Step(
        text="Connect the diagonals to the sides: for a parallelogram, "
             "long^2 - short^2 = 4ab*cos(alpha).",
        claim="d_long^2 - d_short^2 = 4ab*cos(alpha)",
        check=lambda c: (c["d_long"]**2 - c["d_short"]**2,
                         4 * c["a"] * c["b"] * math.cos(c["alpha"])),
    ),
    Step(
        text="Build the base area: area = ab*sin(alpha) = (1/4)*H^2*"
             "(cot^2 beta - cot^2 gamma)*tan(alpha).",
        claim="base area = (1/4)H^2 (cot^2 b - cot^2 g) tan(alpha)",
        check=lambda c: (c["base_area"],
                         0.25 * c["H"]**2 *
                         (_cot(c["beta"])**2 - _cot(c["gamma"])**2) *
                         math.tan(c["alpha"])),
    ),
    Step(
        text="Multiply by the height. Volume = base area * H, which tidies via "
             "cot^2 b - cot^2 g = sin(g+b)sin(g-b)/(sin^2 b sin^2 g) into the "
             "answer.",
        claim="(1/4)H^3 (cot^2 b - cot^2 g) tan(a) equals the sin-form answer",
        check=lambda c: (
            0.25 * c["H"]**3 *
            (_cot(c["beta"])**2 - _cot(c["gamma"])**2) * math.tan(c["alpha"]),
            c["H"]**3 * math.sin(c["gamma"] + c["beta"]) *
            math.sin(c["gamma"] - c["beta"]) * math.tan(c["alpha"]) /
            (4 * math.sin(c["beta"])**2 * math.sin(c["gamma"])**2),
        ),
    ),
]


def true_answer(c):
    return c["volume_true"]


problem = Problem(
    pid="prism_12434",
    source="Skanavi 12.434",
    statement_ru="Основанием прямой призмы служит параллелограмм с острым углом α. "
                 "Диагонали призмы составляют с плоскостью основания углы β и γ "
                 "(β < γ). Найти объём призмы, если её высота равна H.",
    statement_en="The base of a right prism is a parallelogram with acute angle α. "
                 "The prism's diagonals make angles β and γ (β < γ) with the base. "
                 "Find the volume, given height H.",
    symbols=[alpha, beta, gamma, H],
    answer=answer,
    plan=plan,
    mode="numeric",
    construct=construct,
    true_answer=true_answer,
    sampler=sampler,
    known_answer=known_answer,
    trials=2000,
)

"""
Core of the geometry solver + verifier.

The design keeps two things strictly apart:

  * The SOLVER (an AI, elsewhere) proposes a PLAN: an ordered list of human-style
    steps, each carrying a machine-checkable CLAIM, plus a final answer written as
    a formula in the problem's given symbols.

  * The VERIFIER (this module - ordinary deterministic code, no AI) independently
    rebuilds the real geometry from first principles and checks every claim against
    it. It never uses the proposed answer to do the checking.

Two checking modes, both deterministic:

  * numeric sampling - build the real figure with many random concrete values,
    and confirm each claim holds every time (overwhelming evidence).
  * symbolic exact  - build the figure with exact symbols and prove each claim
    with exact algebra (a proof, once).

A step is confirmed only when the verifier confirms it. The solver cannot mark
its own work: the green check comes from here.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Optional

import sympy as sp


# ---------------------------------------------------------------------------
# A claim is "these two quantities are equal". The verifier confirms it.
# check(ctx) receives the construction dict and returns (lhs, rhs).
# ---------------------------------------------------------------------------

@dataclass
class Step:
    text: str                                   # plain-language description (from the solver)
    claim: str                                  # short statement of what must hold
    check: Callable[[dict], tuple]              # ctx -> (lhs, rhs); verifier confirms lhs == rhs


@dataclass
class Problem:
    pid: str
    source: str                                 # e.g. "Skanavi 10.392"
    statement_ru: str
    statement_en: str
    symbols: list                               # sympy symbols for the givens
    answer: sp.Expr                             # the solver's final answer, in `symbols`
    plan: list                                  # list[Step]
    mode: str                                   # "numeric" or "symbolic"
    # ground-truth construction (first principles, never uses `answer`):
    construct: Callable[..., dict]              # params -> ctx dict of named quantities
    true_answer: Callable[[dict], object]       # ctx -> the real answer value
    sampler: Optional[Callable[[], dict]] = None  # -> dict of concrete param values (numeric mode)
    known_answer: Optional[sp.Expr] = None      # the book's printed answer, if revealed
    trials: int = 2000
    tol: float = 1e-9
    # --- equation mode only: the original equation is its own oracle ---
    lhs_num: Optional[Callable[[float], float]] = None   # original left side
    rhs_num: Optional[Callable[[float], float]] = None   # original right side
    valid: Optional[Callable[[float], bool]] = None      # domain / constraint test
    is_solution: Optional[Callable[[float], bool]] = None # membership in the answer family
    solution_points: Optional[Callable[[], list]] = None # sample of claimed solutions
    scan_range: Optional[tuple] = None          # (lo, hi, N) dense scan for completeness
    answer_display: str = ""                     # how to print the answer on the card


@dataclass
class StepResult:
    text: str
    claim: str
    ok: bool
    detail: str


@dataclass
class Report:
    pid: str
    source: str
    steps: list                                 # list[StepResult]
    answer_ok: bool
    answer_detail: str
    known_ok: Optional[bool]
    known_detail: str

    @property
    def all_verified(self) -> bool:
        return all(s.ok for s in self.steps) and self.answer_ok


# ---------------------------------------------------------------------------
# Verifier
# ---------------------------------------------------------------------------

def _num(x) -> float:
    return float(x)


def _as_pairs(result):
    """A step's check may return one (lhs, rhs) pair or a list of them."""
    if isinstance(result, list):
        return result
    return [result]


def verify(problem: Problem) -> Report:
    if problem.mode == "symbolic":
        return _verify_symbolic(problem)
    if problem.mode == "equation":
        return _verify_equation(problem)
    return _verify_numeric(problem)


def _verify_numeric(problem: Problem) -> Report:
    # Accumulate per-step pass counts and worst gap across random instances.
    n = problem.trials
    step_fail = [0] * len(problem.plan)
    step_worst = [0.0] * len(problem.plan)
    ans_fail = 0
    ans_worst = 0.0

    for _ in range(n):
        params = problem.sampler()
        ctx = problem.construct(**params)
        # each proposed step (may carry several checks)
        for i, step in enumerate(problem.plan):
            pairs = _as_pairs(step.check(ctx))
            gap = max(abs(_num(l) - _num(r)) for l, r in pairs)
            step_worst[i] = max(step_worst[i], gap)
            if gap > problem.tol:
                step_fail[i] += 1
        # final answer: the solver's formula vs the construction's true answer.
        # The construction reports the true value of each answer symbol in ctx
        # (some are derived, e.g. the diagonal angles follow from the sides).
        subs = {s: ctx[s.name] for s in problem.symbols}
        proposed = _num(problem.answer.evalf(subs=subs))
        true_val = _num(problem.true_answer(ctx))
        gap = abs(proposed - true_val)
        ans_worst = max(ans_worst, gap)
        if gap > problem.tol:
            ans_fail += 1

    steps = []
    for i, step in enumerate(problem.plan):
        ok = step_fail[i] == 0
        detail = (f"held in all {n} random trials (worst gap {step_worst[i]:.2e})"
                  if ok else f"FAILED in {step_fail[i]}/{n} trials")
        steps.append(StepResult(step.text, step.claim, ok, detail))

    answer_ok = ans_fail == 0
    answer_detail = (f"matched the true value in all {n} random trials "
                     f"(worst gap {ans_worst:.2e})" if answer_ok
                     else f"FAILED in {ans_fail}/{n} trials")

    known_ok, known_detail = _check_known(problem)
    return Report(problem.pid, problem.source, steps, answer_ok, answer_detail,
                  known_ok, known_detail)


def _verify_symbolic(problem: Problem) -> Report:
    ctx = problem.construct()
    steps = []
    for step in problem.plan:
        pairs = _as_pairs(step.check(ctx))
        diffs = [sp.simplify(l - r) for l, r in pairs]
        ok = all(d == 0 for d in diffs)
        detail = "proven exactly (symbolic difference simplifies to 0)" if ok \
            else f"FAILED: difference = {[d for d in diffs if d != 0]}"
        steps.append(StepResult(step.text, step.claim, ok, detail))

    proposed = sp.simplify(problem.answer)
    true_val = sp.simplify(problem.true_answer(ctx))
    answer_ok = sp.simplify(proposed - true_val) == 0
    answer_detail = ("matches the exact value computed from the figure"
                     if answer_ok else f"FAILED: {proposed} != {true_val}")

    known_ok, known_detail = _check_known(problem)
    return Report(problem.pid, problem.source, steps, answer_ok, answer_detail,
                  known_ok, known_detail)


def _verify_equation(problem: Problem) -> Report:
    """Equation mode: identity steps are proven symbolically; the solution set is
    confirmed by substituting it back into the ORIGINAL equation and densely
    scanning the domain to show the equation holds nowhere outside that set."""
    ctx = problem.construct()
    steps = []
    solve_slot = None
    for step in problem.plan:
        if step.check is None:        # the "solve" step - filled from the scan below
            steps.append(StepResult(step.text, step.claim, True, "pending"))
            solve_slot = len(steps) - 1
            continue
        pairs = _as_pairs(step.check(ctx))
        diffs = [sp.simplify(l - r) for l, r in pairs]
        ok = all(d == 0 for d in diffs)
        detail = "proven exactly (identity holds)" if ok \
            else f"FAILED: difference = {[d for d in diffs if d != 0]}"
        steps.append(StepResult(step.text, step.claim, ok, detail))

    # (a) every claimed solution really satisfies the original equation
    sub_fail = []
    for x in problem.solution_points():
        if problem.valid is not None and not problem.valid(x):
            sub_fail.append((x, "outside domain"))
        elif abs(problem.lhs_num(x) - problem.rhs_num(x)) > 1e-7:
            sub_fail.append((x, "does not satisfy equation"))

    # (b) completeness: a genuine root is an INTERIOR local minimum of
    # g(x) = |left - right| that reaches ~0. Scanning for those (not just small
    # values) ignores the way both sides tail to 0 at the excluded |tan x| = 1
    # boundary, which is a monotone approach, not an interior minimum.
    lo, hi, N = problem.scan_range
    xs = [lo + (hi - lo) * i / N for i in range(N + 1)]
    g = []
    for xv in xs:
        ok = problem.valid is None or problem.valid(xv)
        g.append(abs(problem.lhs_num(xv) - problem.rhs_num(xv)) if ok else None)

    checked = sum(1 for v in g if v is not None)
    stray = 0
    roots = 0
    for i in range(1, len(xs) - 1):
        if g[i] is None or g[i - 1] is None or g[i + 1] is None:
            continue                       # run boundary - not an interior point
        if g[i] <= g[i - 1] and g[i] <= g[i + 1] and g[i] < 1e-6:
            roots += 1
            if not problem.is_solution(xs[i]):
                stray += 1

    solve_ok = (not sub_fail) and stray == 0
    solve_detail = (
        f"every claimed solution satisfies the original equation; a dense scan of "
        f"{checked} domain points located {roots} genuine roots, all in the "
        f"solution family (no stray roots)" if solve_ok
        else f"FAILED: bad_substitutions={sub_fail[:3]} stray_roots={stray}")

    if solve_slot is not None:
        steps[solve_slot].ok = solve_ok
        steps[solve_slot].detail = solve_detail

    return Report(problem.pid, problem.source, steps, solve_ok, solve_detail,
                  None, "equation solution family (compare to the book by hand)")


def _check_known(problem: Problem):
    if problem.known_answer is None:
        return None, "no printed answer supplied"
    diff = sp.simplify(problem.answer - problem.known_answer)
    if diff == 0:
        return True, "matches the printed answer exactly"
    # numeric fallback for messy forms
    try:
        test = {s: 1.0 + 0.1 * i for i, s in enumerate(problem.symbols)}
        a = float(problem.answer.evalf(subs=test))
        b = float(problem.known_answer.evalf(subs=test))
        if abs(a - b) < 1e-9:
            return True, "matches the printed answer (identical value)"
    except Exception:
        pass
    return False, f"does NOT match printed answer (difference {diff})"


def print_report(r: Report) -> None:
    print(f"\n=== {r.source}  [{r.pid}] ===")
    for i, s in enumerate(r.steps, 1):
        mark = "OK " if s.ok else "XX "
        print(f"  {mark} step {i}: {s.claim}")
        print(f"       {s.detail}")
    amark = "OK " if r.answer_ok else "XX "
    print(f"  {amark} answer: {r.answer_detail}")
    if r.known_ok is not None:
        kmark = "OK " if r.known_ok else "XX "
        print(f"  {kmark} vs book: {r.known_detail}")
    print(f"  => {'ALL STEPS VERIFIED' if r.all_verified else 'VERIFICATION FAILED'}")

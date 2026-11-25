#!/usr/bin/env python3
"""
Run the verifier over every worked problem: check each step, confirm the answer,
and write the card (figure + verified steps) to cards/.

    python solve.py            # verify all, write cards
    python solve.py --quiet    # verify all, no cards

The solver (the AI front-door, under solver/) produces the solution plans that
this verifier checks. The plans for the bundled examples are written out by hand
so the verifier runs with no model key; see solver/README.md to generate them.
"""

import os
import sys

from geosolver.core import verify, print_report
from geosolver.problems import ALL, ANSWER_DISPLAY

FIG_DIR = os.path.join(os.path.dirname(__file__), "geosolver", "figures")
CARD_DIR = os.path.join(os.path.dirname(__file__), "cards")

MODE_NOTE = {
    "symbolic": "Checked by exact symbolic algebra (the difference proves to zero).",
    "numeric": "Checked by thousands of random trials against the real figure.",
    "equation": "Checked by substituting the answer into the original equation and "
                "a dense scan of the domain for any missed root.",
}


def figure_for(pid: str) -> str:
    path = os.path.join(FIG_DIR, f"{pid}.svg")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return ""


def main() -> int:
    quiet = "--quiet" in sys.argv
    if not quiet:
        os.makedirs(CARD_DIR, exist_ok=True)

    all_ok = True
    for problem in ALL:
        report = verify(problem)
        print_report(report)
        all_ok = all_ok and report.all_verified
        if quiet:
            continue
        from geosolver.render import card_html
        html = card_html(
            report,
            statement_ru=problem.statement_ru,
            statement_en=problem.statement_en,
            answer_display=ANSWER_DISPLAY.get(problem.pid, str(problem.answer)),
            figure_svg=figure_for(problem.pid),
            mode_note=MODE_NOTE.get(problem.mode, ""),
        )
        out = os.path.join(CARD_DIR, f"{problem.pid}.html")
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"       card -> {os.path.relpath(out)}")

    print(f"\n{'ALL PROBLEMS VERIFIED' if all_ok else 'SOME VERIFICATIONS FAILED'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

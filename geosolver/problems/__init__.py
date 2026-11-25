"""Registry of worked problems. Each is a Problem the one engine can verify."""

from geosolver.problems.overlap_10392 import problem as overlap_10392
from geosolver.problems.prism_12434 import problem as prism_12434
from geosolver.problems.equation_8407 import problem as equation_8407

ALL = [overlap_10392, prism_12434, equation_8407]

# how to print each answer on its card
ANSWER_DISPLAY = {
    "overlap_10392": "S = R²(8√3 − 9) / 4",
    "prism_12434": "V = H³·sin(γ+β)·sin(γ−β)·tan α / (4·sin²β·sin²γ)",
    "equation_8407": "x = πk,  k ∈ ℤ",
}

# The solver (AI front-door)

The solver reads a problem and produces a **plan** — the steps and the answer —
which the deterministic verifier in [`../geosolver`](../geosolver) then checks.
The solver is an AI, so it needs your own model key; this repo ships no model.

## Run it

```bash
pip install anthropic pyyaml
export ANTHROPIC_API_KEY=sk-...

# from text
python solver/frontdoor.py --text "В круг радиуса R вписаны равносторонний
треугольник и квадрат, имеющие общую вершину. Вычислить площадь общей части."

# from a photo of the problem
python solver/frontdoor.py --image problem.jpg
```

It prints a JSON plan: the family, the givens, the answer, and the step-by-step
reasoning as literal claims a machine can check.

## How the two halves meet

- `prompt.md` tells the model to return a plan in a fixed JSON shape, with every
  step written as literal equalities a verifier can test.
- `config.yaml` sets the model, temperature, and the vision (photo→text) step.
- The verifier's job is to confirm that plan. Its native form is a Python problem
  module (`geosolver/problems/*.py`) — that's how the bundled examples are
  encoded, and why the verifier runs with no key.

## The one piece still to wire

`plan_to_problem()` in `frontdoor.py` is the adapter that turns an arbitrary plan
JSON into a runnable verifier problem — one small translator per family. Until
it's filled in, add a new problem the way the examples are written (as a Python
module) and run `python solve.py`. The JSON plan is deliberately the same shape
those modules encode, so the adapter is a mechanical translation, not new logic.

Nothing about trust depends on this adapter: the verifier is the same
deterministic code either way. The adapter only decides how a plan reaches it.

# Geometry from words — an AI that solves, and plain code that checks it

Ask an AI a math question and it answers with total confidence — whether it's
right or wrong. This is a small system built to show where that can be fixed.

It has two halves:

- **A solver** — an AI reads a problem written in plain words, draws the figure,
  and lays out the solution step by step. This is the clever, fallible part.
- **A verifier** — ordinary, deterministic code (no AI) that independently
  rebuilds the real math and confirms every step before it's shown. A step is
  marked **verified** only when the verifier confirms it; where it can't confirm
  something, it says so instead of bluffing.

The trust lives entirely in the half that **isn't** AI. You don't trust a
calculator because it's smart — you trust it because it can't bluff, gives the
same answer every time, and you can look inside it. The AI even helped write the
verifier, but once written the verifier is just a calculator: plain, reproducible
code anyone can re-run.

This only works where there's a **definite, checkable answer** — "compute the
value" or "solve the equation". It does nothing for judgment, writing, or
prediction, where no deterministic check exists. That boundary is the point:
know which side of it your problem is on.

## What's here

```
geosolver/
  core.py              the verifier engine (deterministic; no AI)
  render.py            turns a verified result into its card (figure + steps)
  problems/            worked examples, each encoded as the verifier checks them
    overlap_10392.py     plane area  — exact symbolic proof
    prism_12434.py       solid volume — thousands of random trials
    equation_8407.py     trig equation — substitution + domain scan
  figures/             the figure for each problem
solver/                the AI front-door (needs your model key; see solver/README.md)
solve.py               run the verifier over every problem, write the cards
cards/                 generated: figure + verified steps, one HTML per problem
```

## Run the verifier (no key needed)

```bash
pip install -r requirements.txt
python solve.py
```

You'll see each step checked and a card written to `cards/`. Example:

```
=== Skanavi 10.392  [overlap_10392] ===
  OK  step 5: overlap area = R^2 (8 sqrt(3) - 9)/4
       proven exactly (symbolic difference simplifies to 0)
  OK  vs book: matches the printed answer exactly
  => ALL STEPS VERIFIED
```

## Three ways the verifier confirms a step

The checking is deterministic every time; only the *method* differs by problem:

- **Exact (symbolic).** Keep the numbers exact (e.g. √3 stays √3) and prove the
  difference is zero. A proof, once. *(10.392)*
- **Random trials.** Build the real figure with thousands of concrete random
  values and confirm the claim holds every time. Overwhelming evidence. *(12.434)*
- **Substitution + scan.** For an equation, put the answer back into the original
  and densely scan the domain for any missed root — the problem is its own
  oracle. *(8.407)*

## The solver (AI half)

The verifier checks *plans*; the solver produces them. See
[`solver/README.md`](solver/README.md). It calls a model, so it needs your own
key — nothing in this repo ships a model. The bundled examples are encoded
directly as the verifier's problem modules so the whole verifier runs with no
key at all.

## Scope, honestly

Template-based: it handles defined families (plane area, solid volume, trig
equations), and you add one family at a time. It is not a general "any problem"
solver — that's a research project. And it only covers problems with a definite,
checkable answer. Everything the verifier confirms, anyone can re-run and get the
same result.

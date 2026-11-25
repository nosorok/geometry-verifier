#!/usr/bin/env python3
"""
The SOLVER half: read a problem (text or photo) and ask a model for a solution
PLAN, which the deterministic verifier then checks.

This file calls a model API, so it needs your own key:

    export ANTHROPIC_API_KEY=sk-...
    python solver/frontdoor.py --text "В круг радиуса R вписаны ..."
    python solver/frontdoor.py --image problem.jpg

It is intentionally thin. The model does the solving; the value and the trust
come from the verifier in ../geosolver, which this hands off to.

Scope note (honest): the bundled example problems are encoded directly as Python
problem modules (geosolver/problems/*.py) — that is the verifier's native, fully
runnable form. This front-door shows the model producing the plan JSON for a new
problem. Turning an arbitrary plan JSON into a runnable verifier problem is the
one adapter still to be written per family; `plan_to_problem` marks exactly where
it plugs in.
"""

import argparse
import base64
import json
import os
import sys

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(__file__)


def load_config():
    path = os.path.join(HERE, "config.yaml")
    if yaml is None:
        raise SystemExit("Please `pip install pyyaml` to read config.yaml.")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_prompt(cfg):
    with open(os.path.join(HERE, cfg["prompt_file"]), encoding="utf-8") as f:
        return f.read()


def _client():
    try:
        import anthropic
    except ImportError:
        raise SystemExit("Please `pip install anthropic` to run the solver.")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY to your key first.")
    return anthropic.Anthropic()


def read_image_to_text(cfg, image_path: str) -> str:
    """Transcribe a photographed problem to text (vision)."""
    client = _client()
    with open(image_path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()
    media = "image/jpeg" if image_path.lower().endswith((".jpg", ".jpeg")) else "image/png"
    msg = client.messages.create(
        model=cfg["model"], max_tokens=cfg["max_tokens"], temperature=0,
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64",
                                         "media_type": media, "data": data}},
            {"type": "text", "text": cfg["vision"]["ocr_instruction"]},
        ]}],
    )
    return msg.content[0].text.strip()


def propose_plan(cfg, prompt: str, problem_text: str) -> dict:
    """Ask the model for a solution plan (JSON)."""
    client = _client()
    msg = client.messages.create(
        model=cfg["model"], max_tokens=cfg["max_tokens"],
        temperature=cfg["temperature"], system=prompt,
        messages=[{"role": "user", "content":
                   f"Problem:\n{problem_text}\n\nReturn the JSON plan only."}],
    )
    text = msg.content[0].text.strip()
    # tolerate a ```json fence
    if text.startswith("```"):
        text = text.split("```", 2)[1].lstrip("json").strip()
    return json.loads(text)


def plan_to_problem(plan: dict):
    """Adapter: turn a model's plan JSON into a runnable geosolver Problem.

    This is the one integration piece still to build, one small adapter per
    family. Until then, the bundled examples live as Python problem modules in
    geosolver/problems/, which the verifier runs directly. The plan JSON above is
    exactly the shape those modules encode, so the adapter is a mechanical
    translation, not new logic.
    """
    raise NotImplementedError(
        "Per-family plan->Problem adapter not wired yet; the bundled examples run "
        "from geosolver/problems/*.py. See README."
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Solver front-door (AI half).")
    ap.add_argument("--text", help="problem stated as text")
    ap.add_argument("--image", help="path to a photo of the problem")
    args = ap.parse_args()

    cfg = load_config()
    prompt = load_prompt(cfg)

    if args.image:
        problem_text = read_image_to_text(cfg, args.image)
        print("# transcribed problem:\n" + problem_text + "\n")
    elif args.text:
        problem_text = args.text
    else:
        ap.error("give --text or --image")

    plan = propose_plan(cfg, prompt, problem_text)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    print("\n# Next: hand this plan to the verifier (geosolver). The bundled "
          "examples already run via `python solve.py`.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

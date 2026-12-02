"""Measure the scope guard's classifier against labelled cases, on a live Ollama.

    cd owui && uv run python evals/guard_eval.py [--model qwen3:8b] [--ollama http://localhost:11434]

Not part of the test suite: it needs a running Ollama. Run it after changing the guard's prompt,
scope or model, and add the case to guard_cases.json whenever a colleague reports a wrong verdict.
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "functions"))

from scope_guard import Filter  # noqa: E402


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3:8b")
    parser.add_argument("--ollama", default="http://localhost:11434")
    args = parser.parse_args()

    guard = Filter()
    guard.valves.model = args.model
    guard.valves.ollama_url = args.ollama
    cases = json.loads((HERE / "guard_cases.json").read_text())

    wrong = 0
    for case in cases:
        start = time.monotonic()
        verdict = await guard.classify(case["message"], "")
        ok = verdict is case["in_scope"]
        wrong += not ok
        mark = "ok " if ok else "BAD"
        print(f"{mark} {verdict!s:5} {time.monotonic() - start:5.2f}s  {case['message']}")
    print(f"\n{len(cases) - wrong}/{len(cases)} correct with {args.model}")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

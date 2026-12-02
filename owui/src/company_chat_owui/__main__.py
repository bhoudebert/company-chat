"""owui: `owui pdfs` renders knowledge Markdown to PDF; `owui seed` configures Open WebUI."""

from __future__ import annotations

import argparse
from pathlib import Path

from reportlab import rl_config

from . import pdfs
from .seed import seed

rl_config.invariant = 1  # reproducible PDFs: no timestamps, so re-rendering does not change git


def repo_root() -> Path:
    here = Path.cwd().resolve()
    for candidate in (here, *here.parents):
        if (candidate / "compose.yaml").exists():
            return candidate
    raise SystemExit("run from inside the repository (compose.yaml not found)")


def main() -> None:
    parser = argparse.ArgumentParser(prog="owui", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("pdfs", help="render knowledge/<collection>/*.md into PDFs")
    sub.add_parser("seed", help="install functions, knowledge and model presets (idempotent)")
    args = parser.parse_args()

    root = repo_root()
    if args.command == "pdfs":
        for path in pdfs.render_tree(root / "knowledge"):
            print(f"rendered {path.relative_to(root)}")
    elif args.command == "seed":
        seed(root)


if __name__ == "__main__":
    main()

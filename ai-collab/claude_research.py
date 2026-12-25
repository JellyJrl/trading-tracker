from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DIR = HERE / "reports"
load_dotenv(HERE / ".env")


def load_context() -> str:
    sections: list[str] = []
    for relative in ("README.md", "RESEARCH.md"):
        path = ROOT / relative
        if path.exists():
            sections.append(f"\n\n===== {relative} =====\n{path.read_text(encoding='utf-8')}")
    data_path = ROOT / "data.json"
    if data_path.exists():
        raw = data_path.read_text(encoding="utf-8")
        sections.append(f"\n\n===== data.json (truncated if large) =====\n{raw[:12000]}")
    return "".join(sections)[:45000] or "No project documents found."


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a Claude-only trading research review.")
    parser.add_argument("--question", required=True, help="The research question.")
    parser.add_argument("--model", default=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-6"))
    args = parser.parse_args()

    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is missing from the environment.")

    system = (
        "You are a sceptical quantitative trading research auditor. Separate source facts, "
        "assumptions, and inferences. Identify look-ahead bias, survivorship bias, selection "
        "bias from repeated testing, missing data, realistic costs and slippage, leverage, "
        "margin, correlation, and portfolio-level exposure. Never claim a backtest proves "
        "future profitability. Do not invent results or silently reconcile conflicting figures. "
        "Do not change strategy rules or recommend live trading. If evidence is insufficient, "
        "state exactly what additional data or test is needed."
    )
    prompt = (
        f"RESEARCH QUESTION\n{args.question}\n\n"
        f"PROJECT MATERIAL\n{load_context()}\n\n"
        "Audit the supplied material. Preserve its terminology and distinguish what the "
        "documents actually establish from your own inference. Prioritise the most important "
        "falsifiable tests. Explicitly list uncertainties and any conflicting reported figures."
    )

    client = Anthropic()
    print(f"Sending research request to {args.model}...")
    response = client.messages.create(
        model=args.model,
        max_tokens=6000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    answer = "\n".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-UTC")
    report_path = OUT_DIR / f"claude-review-{stamp}.md"
    report_path.write_text(
        f"# Claude trading research review\n\n"
        f"- Date: {stamp}\n- Model: {args.model}\n"
        f"- Question: {args.question}\n\n{answer}\n\n"
        "---\n\n*AI-generated research. Verify claims independently. "
        "This script does not change strategy rules or place trades.*\n",
        encoding="utf-8",
    )
    print(f"Saved report: {report_path}")


if __name__ == "__main__":
    main()

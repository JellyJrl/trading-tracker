from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = Path(__file__).resolve().parent / "reports"
MAX_CONTEXT_CHARS = 45_000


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
    context = "".join(sections)
    return context[:MAX_CONTEXT_CHARS] or "No project documents found."


def ask_openai(client: OpenAI, model: str, system: str, prompt: str) -> str:
    response = client.responses.create(
        model=model,
        instructions=system,
        input=prompt,
    )
    return response.output_text


def ask_claude(client: Anthropic, model: str, system: str, prompt: str) -> str:
    response = client.messages.create(
        model=model,
        max_tokens=5000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "\n".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a research discussion between OpenAI and Claude.")
    parser.add_argument("--question", required=True, help="The research question for both models.")
    parser.add_argument("--rounds", type=int, default=2, choices=range(1, 5), help="Critique rounds (1-4).")
    args = parser.parse_args()

    if not os.getenv("OPENAI_API_KEY") or not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY and ANTHROPIC_API_KEY in your local environment first.")

    openai_model = os.getenv("OPENAI_MODEL", "gpt-6")
    claude_model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
    openai_client = OpenAI()
    claude_client = Anthropic()
    context = load_context()

    system = (
        "You are an independent quantitative trading research auditor. Be sceptical and precise. "
        "Separate facts from assumptions, identify missing data, look-ahead and survivorship bias, "
        "selection bias from repeated testing, realistic costs/slippage, leverage, margin and "
        "portfolio-level exposure. Never claim a backtest proves future profitability. "
        "Do not change strategy rules or recommend live trading. Do not invent test results. "
        "If evidence is insufficient, say exactly what additional data or test is required."
    )
    shared = (
        f"RESEARCH QUESTION\n{args.question}\n\n"
        f"PROJECT MATERIAL\n{context}\n\n"
        "Assess the current evidence, strongest weaknesses, and the next falsifiable tests. "
        "Quote relevant rules or figures accurately and flag inconsistencies."
    )

    transcript: list[str] = []
    print("Round 1: OpenAI independent review...")
    openai_text = ask_openai(openai_client, openai_model, system, shared)
    transcript.append("# OpenAI — independent review\n\n" + openai_text)

    for round_number in range(1, args.rounds + 1):
        print(f"Round {round_number}: Claude critique...")
        claude_prompt = (
            shared + "\n\nOPENAI REVIEW TO CRITIQUE\n" + openai_text
            + "\n\nChallenge errors and weak reasoning. Add independent evidence-based analysis."
        )
        claude_text = ask_claude(claude_client, claude_model, system, claude_prompt)
        transcript.append(f"# Claude — critique {round_number}\n\n{claude_text}")

        print(f"Round {round_number}: OpenAI response...")
        openai_prompt = (
            shared + "\n\nCLAUDE CRITIQUE\n" + claude_text
            + "\n\nRespond to the strongest criticisms. Correct your earlier claims where warranted. "
            "State what remains disputed."
        )
        openai_text = ask_openai(openai_client, openai_model, system, openai_prompt)
        transcript.append(f"# OpenAI — response {round_number}\n\n{openai_text}")

    print("Final: Claude summary...")
    final_prompt = (
        shared + "\n\nFULL DISCUSSION\n" + "\n\n".join(transcript)
        + "\n\nGive a balanced final assessment: points of agreement, unresolved disagreements, "
        "claims needing verification, and a ranked list of next tests. Do not force consensus."
    )
    final_text = ask_claude(claude_client, claude_model, system, final_prompt)
    transcript.append("# Claude — final synthesis\n\n" + final_text)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-UTC")
    report_path = OUT_DIR / f"research-{stamp}.md"
    report = (
        f"# AI research discussion\n\n"
        f"- Date: {stamp}\n- Question: {args.question}\n"
        f"- OpenAI model: {openai_model}\n- Anthropic model: {claude_model}\n"
        f"- Critique rounds: {args.rounds}\n\n"
        + "\n\n---\n\n".join(transcript)
        + "\n\n---\n\n*AI-generated research discussion. Verify all claims independently; "
          "no strategy changes or trades were made by this script.*\n"
    )
    report_path.write_text(report, encoding="utf-8")
    print(f"Saved report: {report_path}")


if __name__ == "__main__":
    main()

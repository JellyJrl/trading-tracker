# AI research collaboration (local starter)

This is an opt-in research assistant for the trading-tracker project. It calls the OpenAI and Anthropic APIs, gives each model the same project context, lets them critique each other's analysis, and writes a Markdown report locally.

## Safety defaults
- Research only. It does not place trades, control TradingView, or change the live strategy.
- It does not commit or push reports automatically.
- API keys are read from environment variables; never put real keys in this folder or Git.
- Review API usage and set provider spending limits. API charges are separate from ChatGPT/Claude subscriptions.
- Treat model output as hypotheses, not proof. Verify backtests, data quality, costs, survivorship bias, and portfolio-level drawdowns.

## Windows setup

1. Install Python 3.11 or newer.
2. Open PowerShell in a local clone of this repository.
3. Create and activate a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   py -m pip install -r ai-collab\requirements.txt
   ```

5. Copy `ai-collab/.env.example` to `ai-collab/.env` and fill in the two replacement keys using a local text editor on your PC. This file is ignored by Git. Never upload it, commit it, or paste its contents into chat. For stronger protection, use Windows Credential Manager instead.

6. Run a small, low-cost test:

   ```powershell
   py ai-collab\collaborate.py --question "Audit the assumptions and reproducibility of the current backtest results." --rounds 1
   ```

Reports are written to `ai-collab/reports/` and are ignored by Git by default through the script's local-output convention. Before sharing a report, inspect it for sensitive data.

## Models and cost
Default model names are configurable:
- OpenAI: `OPENAI_MODEL` (default `gpt-6`)
- Anthropic: `ANTHROPIC_MODEL` (default `claude-sonnet-4-5`)

Check the providers' current model availability and pricing before running. If a model name is unavailable to your API account, set the corresponding environment variable to a model your account supports.

## Collaboration loop
1. OpenAI writes an independent first review.
2. Claude critiques that review and adds its own analysis.
3. OpenAI responds to Claude's critique.
4. Claude gives a final response and lists unresolved disagreements.

The script includes the repository README and research notes as context when present. It does not execute the backtest automatically yet; that will be a separately validated next step.

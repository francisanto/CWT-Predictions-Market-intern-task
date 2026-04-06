# CrowdWisdomTrading Prediction AI Agent

Python backend project for the CWT intern assessment.

This solution implements an agentic flow for:

- Finding consistent traders from Polymarket and Kalshi data adapters
- Mapping traders/events into niches (NBA / Politics / Weather / General)
- Enriching event context using APIFY scraping
- Producing copy-trading recommendations via OpenRouter LLM
- Running a closed learning loop (feedback persisted in SQLite)

## Tech Stack

- Python
- Hermes Agent integration adapter (`run_agent.AIAgent`) + resilient fallback flow
- OpenRouter (free model supported)
- APIFY
- SQLite

## Project Structure

- `src/cwt_agent/config.py` - environment/config handling
- `src/cwt_agent/providers.py` - OpenRouter + APIFY clients
- `src/cwt_agent/collectors.py` - market trader data collectors (seeded adapters)
- `src/cwt_agent/engine.py` - orchestrated recommendation flow
- `src/cwt_agent/learning_loop.py` - closed-loop feedback storage and score adjustment
- `src/cwt_agent/hermes_adapter.py` - Hermes framework adapter
- `src/cwt_agent/main.py` - CLI commands
- `examples/` - sample inputs and outputs

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

Optional (recommended for full Hermes framework path):

```bash
pip install git+https://github.com/NousResearch/hermes-agent.git
```

3. Configure environment variables:

```bash
cp .env.example .env
```

Set:
- `OPENROUTER_API_KEY`
- `APIFY_TOKEN`
- optional: `OPENROUTER_MODEL`, `APIFY_ACTOR_ID`, `DATABASE_PATH`

## Run

From project root:

```bash
PYTHONPATH=src python run.py run --event "US election winner 2028"
```

Store post-trade feedback:

```bash
PYTHONPATH=src python run.py feedback --event "US election winner 2028" --trader-id "0xA91...2f3" --pnl 8.4 --outcome win
```

## Sample I/O

See:
- `examples/sample_input.txt`
- `examples/sample_output.txt`

## APIFY Tokens Used

You must add your APIFY token in `.env` before submission.
Include the exact actor and token used in your email deliverable as requested by CWT.

## Notes for Submission

- Push this repository to GitHub/GitLab
- Include:
  - repo link
  - APIFY token/actor used
  - sample outputs (provided in `examples/`)
  - brief explanation of architecture


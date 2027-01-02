# Ship 30

My work for the [Ship 30](https://theagenticdev.dev/ship30) challenge. Each day builds on the official starter template, [KomalSrinivasan/ship30-starter](https://github.com/KomalSrinivasan/ship30-starter), which also provides the sample data (`prices.json` and `data/chat.jsonl` for day 2).

## How to run

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. `cp .env.example .env`, then fill in the three values
4. `python ask.py "What is a token in one sentence?" > evidence/day-01.json`

## Day 2: token budget

`python budget.py data/chat.jsonl --context 1000 --reserve 200`

Drops the oldest non-system messages until the history fits `context - reserve`, then prices it for each model in `prices.json`. Token counts are estimates (`ceil(chars / 4) + 4` per message). No model calls.

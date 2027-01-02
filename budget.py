import argparse
import json
import math
import sys
from pathlib import Path

# prices.json sits next to this script, in the repo root.
PRICES_PATH = Path(__file__).resolve().parent / "prices.json"


def fail(error):
    print(json.dumps({"error": error}))
    sys.exit(1)


def estimate_tokens(message):
    # len() counts Unicode code points. The + 4 covers role and formatting.
    return math.ceil(len(message["content"]) / 4) + 4


def count_tokens(messages):
    return sum(estimate_tokens(message) for message in messages)


def trim(messages, budget):
    """Drop the oldest non-system messages until the history fits the budget."""
    kept = list(messages)
    while count_tokens(kept) > budget:
        oldest = next(
            (i for i, message in enumerate(kept) if message["role"] != "system"),
            None,
        )
        # Only system messages are left, and those are never dropped.
        if oldest is None:
            break
        del kept[oldest]
    return kept


def estimate_cost(input_tokens, output_tokens, price):
    cost = (
        input_tokens * price["input_per_mtok"] / 1_000_000
        + output_tokens * price["output_per_mtok"] / 1_000_000
    )
    return round(cost, 6)


def read_messages(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def main():
    parser = argparse.ArgumentParser(
        description="Trim a chat history to a token budget and price it."
    )
    parser.add_argument("path", help="JSONL file with one message per line")
    parser.add_argument("--context", type=int, required=True, help="context window size")
    parser.add_argument("--reserve", type=int, required=True, help="tokens kept for the reply")
    args = parser.parse_args()

    if args.context <= 0 or args.reserve < 0:
        fail("invalid_flags")
    if args.reserve >= args.context:
        fail("reserve_too_large")

    messages = read_messages(args.path)
    models = json.loads(PRICES_PATH.read_text(encoding="utf-8"))["models"]

    budget = args.context - args.reserve
    kept = trim(messages, budget)
    tokens_after = count_tokens(kept)

    result = {
        "tokens_before": count_tokens(messages),
        "tokens_after": tokens_after,
        "kept": len(kept),
        "dropped": len(messages) - len(kept),
        "fits": tokens_after <= budget,
        "cost_usd": {
            name: estimate_cost(tokens_after, args.reserve, price)
            for name, price in models.items()
        },
    }
    print(json.dumps(result))


if __name__ == "__main__":
    main()

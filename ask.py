import json
import os
import sys
import time

from dotenv import load_dotenv
from openai import OpenAI


def main():
    # Use .env to fill in settings that aren't already set in the shell.
    load_dotenv()

    required_settings = ["LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"]
    settings = {}
    missing_settings = []
    for name in required_settings:
        value = os.environ.get(name)
        if value:
            settings[name] = value
        else:
            missing_settings.append(name)

    # Send errors to stderr so stdout is reserved for the answer.
    if missing_settings:
        name = missing_settings[0]
        print(json.dumps({"error": f"missing {name}"}))
        print(f"Set {name} in .env or your shell.", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) < 2:
        print(json.dumps({"error": 'Usage: python ask.py "your prompt"'}), file=sys.stderr)
        sys.exit(1)

    # sys.argv[0] is the script name. The question comes right after it.
    question = sys.argv[1]
    client = OpenAI(
        base_url=settings["LLM_BASE_URL"],
        api_key=settings["LLM_API_KEY"],
    )

    # Start the timer just before sending the question.
    start_time = time.perf_counter()
    response = client.chat.completions.create(
        model=settings["LLM_MODEL"],
        messages=[{"role": "user", "content": question}],
    )
    elapsed_seconds = time.perf_counter() - start_time

    # Take the first answer and turn the token counts into a dictionary.
    answer = response.choices[0].message.content
    result = {
        "answer": answer,
        "model": response.model,
        "usage": response.usage.model_dump(exclude_unset=True),
        "latency_ms": int(elapsed_seconds * 1000),
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

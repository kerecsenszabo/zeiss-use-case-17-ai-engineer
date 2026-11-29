"""Run the Data Agent from the command line."""

from __future__ import annotations

import argparse
import json

from .agent import ask

DEMOS = [
    "How many response wafers have no equipment 1 sensor record?",
    "For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes?",
    "Which recipe or process chamber caused lot 2, wafer 1 to fail?",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", help="Question to ask")
    parser.add_argument(
        "--demo", action="store_true", help="Run all three demonstration questions"
    )
    args = parser.parse_args()
    if not args.question and not args.demo:
        parser.error("provide a question or use --demo")
    questions = DEMOS if args.demo else [args.question]
    for question in questions:
        result = ask(question, conversation_id="cli-demo")
        print(json.dumps({"question": question, **result.model_dump()}, indent=2))


if __name__ == "__main__":
    main()

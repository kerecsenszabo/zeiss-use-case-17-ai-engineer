#!/usr/bin/env python3
"""Run assertions for the three required demonstration paths."""

from __future__ import annotations

from zeiss_data_agent.agent import ask

CASES = [
    (
        "How many response wafers have no equipment 1 sensor record?",
        "answered",
        ["348", "response.csv", "equipment1.csv"],
    ),
    (
        "For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes?",
        "answered",
        ["sensor_21", "sensor_3", "association", "root cause"],
    ),
    (
        "Which recipe or process chamber caused lot 2, wafer 1 to fail?",
        "insufficient_evidence",
        ["insufficient evidence", "does not contain recipe"],
    ),
]


def main() -> None:
    for question, expected_status, expected_phrases in CASES:
        response = ask(question, conversation_id="automated-demo-check")
        answer_and_evidence = " ".join(
            [response.answer]
            + [
                f"{item.source or ''} {item.chunk_id or ''} {' '.join(item.source_files)}"
                for item in response.evidence
            ]
        ).lower()
        assert response.status == expected_status, (question, response.status)
        for phrase in expected_phrases:
            assert phrase.lower() in answer_and_evidence, (question, phrase)
        print(f"PASS [{response.status}] {question}")


if __name__ == "__main__":
    main()

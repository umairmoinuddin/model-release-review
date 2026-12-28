"""Evaluate 16 shadow decisions without approving or modifying a release."""

import json
import sys

from review import reasons


def assess(predictions):
    if len(predictions) != 16 or any(
        x not in ("answer", "abstain") or y not in ("answer", "abstain")
        for x, y in predictions
    ):
        raise ValueError("Expected the 16 labeled answerability decisions")
    metrics = {
        "cases": 16,
        "correct": sum(x == y for x, y in predictions),
        "answered": sum(y == "answer" for x, y in predictions),
        "answered_when_should_abstain": sum(
            x == "abstain" and y == "answer" for x, y in predictions
        ),
    }
    issues = reasons(
        {
            "metrics": metrics,
            "candidate": "shadow",
            "owner": "lab",
            "suite": "travel-v1",
        }
    )
    return {
        "metrics": metrics,
        "issues": issues,
        "state": "HOLD" if issues else "REVIEW_ONLY",
    }


if __name__ == "__main__":
    print(json.dumps(assess(json.load(sys.stdin))))

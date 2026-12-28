"""Reproduce the synthetic comparison with the Python standard library."""

import json


def compare():

    from review import decision, evaluate, examples

    reports = examples()
    result = {}
    for report in reports:
        m = report["metrics"]
        approval = decision(report, "approve")
        state = evaluate(report, [approval], {"reviewer-b"})["state"]
        result[report["candidate"]] = {
            "accuracy_only_pass": m["correct"] / m["cases"] >= 0.9,
            "after_simulated_approval": state,
        }
    candidate = reports[1]
    log = [decision(candidate, "approve")]
    result["after_withdrawal"] = evaluate(
        candidate, log + [decision(candidate, "withdraw")], {"reviewer-b"}
    )["state"]
    changed = {**candidate, "candidate": "new-revision"}
    result["stale_approval"] = evaluate(changed, log, {"reviewer-b"})["state"]
    return result


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True, allow_nan=False))

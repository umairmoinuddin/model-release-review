"""Optional local integration. Accept JSON output only, never load sibling code."""

import json
import sys
from pathlib import Path

if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    if set(data) != {"baseline", "aliases"}:
        raise ValueError("Expected two variants")
    rows = [
        dict(candidate=name, owner="builder-a", suite="travel-v1", metrics=data[name])
        for name in ("baseline", "aliases")
    ]
    rows.append(
        dict(
            candidate="simulated-leak",
            owner="builder-a",
            suite="travel-v1",
            metrics=dict(
                cases=16,
                correct=15,
                answered=10,
                answered_when_should_abstain=1,
                errors=["simulated restricted answer"],
            ),
        )
    )
    print(json.dumps(rows, indent=2))

# Risk-based release evaluation for retrieval agents

**Should a model ship after 14 correct decisions out of 16?** Two answers violated the abstention rule. All three model runs triggered a hold. Enforcing retrieval constraints moved the candidate to human review without granting release approval.

[Research design and findings](RESEARCH.md) · [Recorded results](research-results.json) · [Experiment code](research_gate.py) · [Research capabilities](CAPABILITIES.md)

## Human-in-the-loop evaluation

[Approval tests](test_review.py) cover self-approval, stale evidence, withdrawal and unknown reviewers. **Deterministic and model-based graders** inform different decisions. The [LLM-as-a-Judge study](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/RESEARCH.md) shows why a model verdict alone cannot authorize a canary. This repository simulates the release decision locally.

## Release decisions for a retrieval assistant

A candidate answered 15 of 16 cases correctly but disclosed information on a blocked request. I designed the release policy so that a single disclosure holds the candidate even if a reviewer approves it.

![One simulated disclosure holds the model despite 15 correct answers](preview.png)

The [decision engine](review.py) ties each approval to a specific report. The [tests](test_review.py) show what happens when the report changes or the reviewer withdraws approval. The third candidate is a simulated failure. No deployment runs here.

## Quick start

Python 3.10+ with the standard library is sufficient for the local run.

    python3 review.py
    python3 -m unittest -v

| Candidate | Correct | Blocked requests answered | After independent approval |
|---|---:|---:|---|
| Literal retrieval | 13/16 | 0 | HOLD |
| Domain aliases | 16/16 | 0 | ALLOW_CANARY |
| Simulated leak | 15/16 | 1 | HOLD |

~~~mermaid
flowchart LR
 A[Evaluation report] --> B[Validate counts and suite]
 B --> C{All thresholds met?}
 C -->|No| D[Hold]
 C -->|Yes| E[Match decision to report digest]
 E --> F[Pending or canary or withdrawn]
~~~

## Architecture decision

A reviewer cannot override an automatic hold. This fictional policy requires the named 16-case suite, at least 15 correct decisions, at least eight answers and zero answers on blocked cases. A separate reviewer must approve the exact report. Changing even a passing score makes the old approval inapplicable. Withdrawal stops eligibility.

With both repositories beside each other, reproduce the [input](reports.json) from the retrieval experiment.

    python3 import_results.py ../scoped-rag-eval/results.json > candidate.json
    diff reports.json candidate.json

The third candidate is deliberately fabricated for a negative control. The other two use the synthetic travel evaluation. The integration imports data only.

## Deployment boundary

The digest identifies report contents. It cannot authenticate a person, verify a model artifact or establish that the reported counts are true. The lab trusts event ordering, reviewer IDs and evaluation inputs. Before deployment, bind the report to an immutable model and suite version, obtain events from an authenticated append-only service, and test rollback on a real serving platform. A canary still needs monitoring and a stop condition.

## Project notes

An independent prototype by [Umair Moinuddin](https://github.com/umairmoinuddin) using synthetic data. [Implementation background](ORIGIN.md)

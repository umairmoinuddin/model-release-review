# Risk-based release evaluation for retrieval agents

[![Did rollback restore the expected route? Policy image REPORT, Forced outage 503 · REVIEW, After rollback REPORT. The probe checks the response after rollback on the same boundary input.](story.png)](canary/)

**[Kubernetes rollback experiment](canary/)** · [12,288 authenticated neural requests in 60.42 seconds](https://github.com/umairmoinuddin/model-release-review/actions/runs/52261245467#summary-161615367755) · [Inspect build and latency results](https://github.com/umairmoinuddin/model-release-review/actions/workflows/cluster.yml)

**Can a reviewer reverse a canary decision?** [Run a temporary local HTTP service](staging.py) with `python staging.py`. The [recorded sequence](staging.json) starts stable, rejects missing credentials (401) and owner approval (403), accepts a reviewer (200), serves the aliases candidate name, then accepts withdrawal (200) and returns to stable.

The service checks process-local bearer tokens and binds approval to the report digest for 60 seconds. [Tests](test_staging.py) cover expiration, changed evidence and a disclosure veto. The probe switches a local candidate pointer. It does not move production traffic, authenticate real people or verify a deployed binary. For deployment, bind an immutable build digest to an external reviewer identity and persist the audit trail.

**Should a model ship after 14 correct decisions out of 16?** Two answers violated the abstention rule. All three model runs triggered a hold. Enforcing retrieval constraints moved the candidate to human review without granting release approval.

[Research design and findings](RESEARCH.md) · [Recorded results](research-results.json) · [Experiment code](research_gate.py) · [Research capabilities](CAPABILITIES.md)

## My engineering decisions

- **Design** — I designed a release review where a single disclosure can block a candidate regardless of its overall score.
- **Implementation** — I implemented [approval checks](review.py) and a [local canary simulation](staging.py) that ties each approval to the exact report reviewed.
- **AI assistance** — I used AI to help build the synthetic review prototype and describe its release criteria.
- **What failed** — The model got 14 of 16 decisions right but answered twice when it should have abstained. I held the release.
- **Before production** — I’d bind approvals to authenticated reviewers and the deployed artifact, then rehearse rollback with the on-call team.

## When can a passing accuracy score be dangerous?

| Evidence | What to inspect |
|---|---|
| Source code | [Release policy](review.py) and [three example reports](reports.json) |
| Reproducible experiment | [Run the comparison](evidence.py) and inspect its [recorded output](evidence.json). |
| Baseline | A 90% accuracy threshold accepts both the 16/16 candidate and a simulated 15/16 disclosure. The policy vetoes the latter. |
| Measured failure | A simulated approval cannot clear the disclosure. Changing the candidate leaves a prior approval stale. Withdrawing a valid approval returns WITHDRAWN. |
| Architectural decision | Require independent approval for a specific report. Separate eligibility from the ability to deploy. The simulator trusts reviewer identities. |
| Deployment evidence | [Local startup test](test_evidence.py) and [GitHub Actions runs](https://github.com/umairmoinuddin/model-release-review/actions/workflows/check.yml?query=branch%3Amain). No production deployment is claimed. |

<details>
<summary>Reproduce the result with Python 3.12 and the standard library</summary>

```sh
python evidence.py
python -m unittest -v test_evidence
```

Compare the accuracy-only rule and the gate on the same reports, then replay approval, withdrawal and changed evidence.

The test copies only the listed source files and fixtures into a temporary directory, starts a separate Python process with site packages disabled and compares its output with the recorded JSON. The staged policy runs locally with synthetic events. ALLOW_CANARY is a simulated state. No traffic moved and no production rollback occurred.

</details>

## Human-in-the-loop evaluation

[Approval tests](test_review.py) cover self-approval, stale evidence, withdrawal and unknown reviewers. **Deterministic and model-based graders** inform different decisions. The [LLM-as-a-Judge study](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/main/RESEARCH.md) shows why a model verdict alone cannot authorize a canary. This repository simulates the release decision locally.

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

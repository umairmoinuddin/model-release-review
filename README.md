# Should this assistant reach a canary?

An improved answer rate can hide a new disclosure. This lab compares two recorded retrieval variants and a deliberately unsafe candidate. It produces a decision record and never deploys anything.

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

## Provenance

Independent, AI-assisted portfolio prototype inspired by the **End to End AI Governance System** topic in Krish Naik Academy. All examples are synthetic. The implementation contains no downloaded course code, customer records or employer assets.

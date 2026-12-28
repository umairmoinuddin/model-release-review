# Does rollback restore the actual response?

[Run history and job summaries](https://github.com/umairmoinuddin/model-release-review/actions/workflows/cluster.yml)

[Authenticated run at d55c463](https://github.com/umairmoinuddin/model-release-review/actions/runs/52261245467#summary-161615367755)

| Phase | Requests | Seconds | Requests/s | p50 / p95 / p99 ms |
|---|---:|---:|---:|---|
| Policy image | 512 | 2.48 | 206.2 | 27.79 / 61.40 / 63.17 |
| Neural image | 12,288 | 60.42 | 203.4 | 9.13 / 82.68 / 85.27 |
| Restored policy | 512 | 2.50 | 204.6 | 8.91 / 83.28 / 85.35 |

**Decision.** Keep the rule path. For the boundary input, the neural model predicted HEALTHY instead of REPORT. The guard withheld it. The outage returned 503 with REVIEW, and rollback restored REPORT. The stable phases each held 332 decisions. These measurements validate the test flow and do not estimate production capacity. Each phase has different duration and input mix.

In a disposable Kind cluster, Terraform applies Kubernetes resources via kubectl. The gateway calls a second service over cluster DNS with a separate ephemeral bearer credential and trace context. A policy-only image routes the test input [0, 16, 0] to REPORT. The neural image evaluates [these trained weights](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/9e4f64f/docs/model.js) and holds the disagreement. The probe removes the downstream replicas to force a 503 and REVIEW, rolls back the Deployment revision, restores a replica and requires REPORT again.

The stable and restored phases each send 512 synthetic requests. The neural phase starts with the same cases and repeats the first 128 until at least 60 seconds have elapsed. Six clients exercise each phase. Require matching trace context, successful responses and no disagreement forwarded as a recommendation. The gateway validates short-lived Kubernetes service account tokens against the fresh cluster's issuer and public key, checking audience, expiration and subject. Reject missing credentials, observer identities, tokens meant for another service and malformed inputs. The downstream service has a separate random bearer key. The job summary gives nearest-rank client p50, p95 and p99 milliseconds and one trace per phase. Times exclude Internet ingress. The injected outage is separate.

Run from this folder with Docker, Kind, Terraform 1.11.4, kubectl, jq, OpenSSL and Bash using `bash run.sh` on a disposable runner. A fresh kubeconfig isolates the cluster. State and tokens are temporary. Use only synthetic traffic on an isolated network. The maintainer should stop the rollout on any failed check. The lab tears down its cluster on exit.

This tests a real Kubernetes image change under test traffic. It does not split live users, use enterprise identity, persist telemetry, or enforce the separate local reviewer simulation. Terraform provisions manifests through a creation command and does not reconcile Kubernetes drift. The Python model matches the browser lab on the aggregate error count in the held-out grid.

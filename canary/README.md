# Does rollback restore the actual response?

[Run history and job summaries](https://github.com/umairmoinuddin/model-release-review/actions/workflows/cluster.yml)

In a disposable Kind cluster, Terraform applies Kubernetes resources via kubectl. The gateway calls a second service over cluster DNS with a separate ephemeral bearer credential and trace context. A policy-only image routes the test input [0, 16, 0] to REPORT. The neural image evaluates [these trained weights](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/9e4f64f/docs/model.js) and holds the disagreement. The probe removes the downstream replicas to force a 503 and REVIEW, rolls back the Deployment revision, restores a replica and requires REPORT again.

Each healthy phase sends 512 synthetic requests with six clients. Require matching trace context, successful responses and no disagreement forwarded as a recommendation. Reject missing credentials and malformed inputs. The job summary gives nearest-rank client p50, p95 and p99 milliseconds and one trace per phase. Times exclude Internet ingress. The injected outage is separate.

Run from this folder with Docker, Kind, Terraform 1.11.4, kubectl, OpenSSL and Bash using `bash run.sh` on a disposable runner. A fresh kubeconfig isolates the cluster. State and tokens are temporary. Use only synthetic traffic on an isolated network. The maintainer should stop the rollout on any failed check. The lab tears down its cluster on exit.

This tests a real Kubernetes image change under test traffic. It does not split live users, use enterprise identity, persist telemetry, or enforce the separate local reviewer simulation. Terraform provisions manifests through a creation command and does not reconcile Kubernetes drift. The Python model matches the browser lab on the aggregate error count in the held-out grid.

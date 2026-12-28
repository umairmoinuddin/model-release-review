#!/usr/bin/env bash
set -euo pipefail
# Never target an existing kubeconfig or a shared cluster.
scratch=$(mktemp -d)
export KUBECONFIG="$scratch/config" TF_DATA_DIR="$scratch/tf"
kind create cluster --name routing-lab --wait 120s
trap 'kind delete cluster --name routing-lab' EXIT
for v in stable neural gateway; do
  docker build -q --build-arg VERSION="$v" -t "lab:$v" .
done
kind load docker-image lab:stable lab:neural lab:gateway --name routing-lab
for name in gateway router;do openssl rand -hex 32 | tr -d '\n' > "$scratch/$name"; done
kubectl create secret generic keys --from-file="$scratch/gateway" --from-file="$scratch/router"
terraform init -input=false
terraform validate
terraform apply -input=false -auto-approve -state="$scratch/lab.tfstate"
probe(){
  kubectl rollout status deployment/gateway --timeout=100s
  kubectl rollout status deployment/router --timeout=100s
  kubectl exec deployment/gateway -- python -B probe.py "$1" | tee -a "$scratch/report"
}
probe stable
kubectl set image deployment/router router=lab:neural
probe neural
kubectl scale deployment/router --replicas=0
kubectl wait --for=delete pod -l app=router --timeout=90s
kubectl exec deployment/gateway -- python -B probe.py outage | tee -a "$scratch/report"
kubectl rollout undo deployment/router
kubectl scale deployment/router --replicas=1
probe stable
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]];then
  { echo '### Cluster probe'; echo '~~~'; cat "$scratch/report"; echo '~~~'; } >> "$GITHUB_STEP_SUMMARY"
fi

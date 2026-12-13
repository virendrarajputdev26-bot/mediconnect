#!/usr/bin/env bash
set -euo pipefail

ns="$1"
image="$2"

kubectl -n "$ns" create configmap med-config \
 --from-literal=environment="$ns" --dry-run=client -o yaml | \
 kubectl apply -f -

sed "s|IMAGE_PLACEHOLDER|$image|g" k8s/app.yaml | \
 kubectl -n "$ns" apply -f -

kubectl -n "$ns" rollout status deployment/med --timeout=180s

kubectl -n "$ns" port-forward svc/med 18082:80 > pf.log 2>&1 &
pf=$!

trap 'kill "$pf" 2>/dev/null || true' EXIT

curl --retry 10 --retry-connrefused --retry-delay 2 -fsS \
 http://127.0.0.1:18082/health

curl -fsS http://127.0.0.1:18082/

curl -fsS http://127.0.0.1:18082/appointments

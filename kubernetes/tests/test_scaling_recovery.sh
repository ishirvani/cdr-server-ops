#!/usr/bin/env bash
set -Eeuo pipefail

AUDIT="$HOME/cdr-audit-member04"

export KUBECONFIG="$AUDIT/kubernetes/kubeconfig"

K="$AUDIT/bin/kubectl"

test "$("$K" config current-context)" = "kind-cdr-lab"

k() {
  "$K" --context kind-cdr-lab -n cdr-lab "$@"
}

verify_replicas() {
  k rollout status deployment/cdr-api --timeout=120s

  test "$(k get deployment cdr-api \
    -o jsonpath='{.status.readyReplicas}')" = "$1"
}

echo "===== BASELINE ====="

verify_replicas 1

k get pods -o wide

trap 'k scale deployment/cdr-api --replicas=1 >/dev/null' EXIT

echo "===== SCALE FROM 1 TO 2 ====="

k scale deployment/cdr-api --replicas=2

verify_replicas 2

k get pods -o wide

echo "SCALING: PASS"

echo "===== SELECT TEST POD ====="

OLD=$(k get pods -l app=cdr-api \
  -o jsonpath='{.items[0].metadata.name}')

OLD_UID=$(k get pod "$OLD" \
  -o jsonpath='{.metadata.uid}')

echo "OLD_POD=$OLD"
echo "OLD_UID=$OLD_UID"

echo "===== SIMULATE POD FAILURE ====="

k delete pod "$OLD" --wait=true --timeout=60s

echo "===== VERIFY AUTOMATIC RECOVERY ====="

verify_replicas 2

k get pods -l app=cdr-api -o wide

if k get pods -l app=cdr-api \
  -o jsonpath='{.items[*].metadata.uid}' |
  grep -Fq "$OLD_UID"
then
  echo "ERROR: OLD POD STILL EXISTS"
  exit 1
fi

echo "SELF_HEALING: PASS"

echo "===== VERIFY SERVICE AFTER RECOVERY ====="

k exec deployment/cdr-api -- python -c '
import json
from urllib.request import urlopen

with urlopen("http://cdr-api:8080/health", timeout=5) as r:
    assert r.status == 200
    assert json.load(r)["status"] == "ok"

print("SERVICE AFTER RECOVERY: PASS")
'

echo "===== RESTORE SINGLE REPLICA ====="

k scale deployment/cdr-api --replicas=1

verify_replicas 1

trap - EXIT

k get deployment,rs,pods,svc -o wide

echo "===== MEMBER04 KUBERNETES TEST: PASS ====="

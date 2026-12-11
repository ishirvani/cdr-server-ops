#!/usr/bin/env bash
set -Eeuo pipefail

NAME="cdr-api-monitoring"
PROM="http://127.0.0.1:9090"

sudo -v

alert_state() {
  curl -fsS --max-time 5 "$PROM/api/v1/rules" |
  python3 -c '
import json,sys

rules=json.load(sys.stdin)["data"]["groups"]

for group in rules:
    for r in group["rules"]:
        if r["name"] == "CDRApiDown":
            assert r["health"] == "ok"
            print(r["state"])
            sys.exit(0)

sys.exit(1)
'
}

wait_state() {
  local expected="$1"

  for i in $(seq 1 24); do
    state=$(alert_state || echo unknown)

    echo "$(date -Is) ALERT_STATE=$state"

    if [ "$state" = "$expected" ]; then
      return 0
    fi

    sleep 5
  done

  return 1
}

echo "===== BASELINE ====="

test "$(sudo docker inspect \
  --format '{{.State.Running}}' "$NAME")" = true

test "$(alert_state)" = inactive

echo "BASELINE: PASS"

trap 'sudo docker start "$NAME" >/dev/null || true' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "===== SIMULATE API FAILURE ====="

sudo docker stop -t 5 "$NAME"

wait_state firing

echo "ALERT_FIRING: PASS"

echo "===== RESTORE API ====="

sudo docker start "$NAME"

wait_state inactive

sudo docker exec grafana \
  curl -fsS --max-time 5 \
  http://cdr-api-monitoring:8080/health

echo

echo "ALERT_RECOVERY: PASS"

trap - EXIT INT TERM

echo "===== MEMBER04 RECOVERY TEST: PASS ====="

#!/usr/bin/env bash
# 배포 → lc-api에서 pytest → 세 서버 연결 확인. 하나라도 실패하면 종료 코드 1.
set -euo pipefail
cd "$(dirname "$0")/.."
SSH="ssh -i $HOME/.ssh/live_commerce_vm -o BatchMode=yes"
scripts/deploy.sh
$SSH test@100.100.100.111 "cd /opt/live_commerce/backend && ../.venv/bin/python -m pytest -q"
sleep 2
curl -fsS http://100.100.100.112/api/health > /dev/null            # web → api
curl -fsS http://100.100.100.112/ | grep -q '<div id="app">'      # 프론트 빌드
curl -fsS http://100.100.100.113:9997/v3/paths/list > /dev/null    # MediaMTX
echo "CHECK OK"

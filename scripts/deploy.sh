#!/usr/bin/env bash
# 작업 폴더의 코드를 VM에 올리고 역할별로 배포한다. Git Bash에서 실행.
# 사용: scripts/deploy.sh [api] [web] [media]   (인자가 없으면 셋 다)
set -euo pipefail
cd "$(dirname "$0")/.."
declare -A IP=([api]=100.100.100.111 [web]=100.100.100.112 [media]=100.100.100.113)
SSH="ssh -i $HOME/.ssh/live_commerce_vm -o BatchMode=yes"
for role in "${@:-api web media}"; do
  for r in $role; do
    # git이 추적하거나 무시하지 않는 파일만 보낸다 (.venv, node_modules 제외)
    git ls-files -co --exclude-standard | grep -vxFf <(git ls-files -d; echo /dev/null) | tar -cf - -T - | $SSH "test@${IP[$r]}" "tar -xf - -C /opt/live_commerce"
    $SSH "test@${IP[$r]}" "bash -s $r" < infra/deploy-remote.sh
  done
done

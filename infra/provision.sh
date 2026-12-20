#!/usr/bin/env bash
# VM 역할별 패키지 설치. 사용: ssh test@<vm> 'sudo bash -s <api|web|media>' < infra/provision.sh
set -euo pipefail
ROLE=$1
NODE_VERSION=v26.15.1
MEDIAMTX_VERSION=v1.22.1
OWNER=${SUDO_USER:-test}

export DEBIAN_FRONTEND=noninteractive
apt() { apt-get -o DPkg::Lock::Timeout=600 "$@"; }
# 테스트 VM: 자동 업데이트가 테스트 중에 nginx·MediaMTX를 재시작해 연결이 끊긴다. 보안 업데이트는 필요할 때 직접 apt upgrade.
systemctl disable --now -q apt-daily.timer apt-daily-upgrade.timer
apt update -qq
mkdir -p /opt/live_commerce && chown "$OWNER" /opt/live_commerce

case "$ROLE" in
  api)
    apt install -y -qq python3-venv curl
    mkdir -p /var/lib/live_commerce && chown "$OWNER" /var/lib/live_commerce
    ;;
  web)
    apt install -y -qq nginx ffmpeg curl libatomic1
    if [ ! -x /opt/node/bin/node ]; then
      curl -fsSL "https://nodejs.org/dist/$NODE_VERSION/node-$NODE_VERSION-linux-x64.tar.xz" | tar -xJ -C /opt
      ln -sfn "/opt/node-$NODE_VERSION-linux-x64" /opt/node
      ln -sf /opt/node/bin/node /opt/node/bin/npm /opt/node/bin/npx /usr/local/bin/
    fi
    mkdir -p /var/www/live_commerce && chown "$OWNER" /var/www/live_commerce
    ;;
  media)
    apt install -y -qq ffmpeg curl
    if [ ! -x /opt/mediamtx/mediamtx ]; then
      mkdir -p /opt/mediamtx
      curl -fsSL "https://github.com/bluenviron/mediamtx/releases/download/$MEDIAMTX_VERSION/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz" | tar -xz -C /opt/mediamtx
    fi
    mkdir -p /var/lib/mediamtx/recordings && chown -R "$OWNER" /var/lib/mediamtx
    ;;
  *) echo "unknown role: $ROLE" >&2; exit 1 ;;
esac
echo "PROVISION-OK $ROLE"

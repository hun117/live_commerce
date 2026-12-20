#!/usr/bin/env bash
# VM 안에서 역할별 배포. scripts/deploy.sh가 호출한다.
set -euo pipefail
cd /opt/live_commerce
case "$1" in
  api)
    [ -d .venv ] || python3 -m venv .venv
    .venv/bin/pip install -q -r backend/requirements.txt
    sudo install -d /etc/live_commerce
    [ -f /etc/live_commerce/api.env ] || sudo cp infra/api.env.example /etc/live_commerce/api.env
    sudo cp infra/systemd/lc-api.service /etc/systemd/system/
    sudo systemctl daemon-reload && sudo systemctl enable -q lc-api && sudo systemctl restart lc-api
    ;;
  web)
    (cd frontend && npm ci --silent --no-audit --no-fund && npm run build --silent)
    rm -rf /var/www/live_commerce/* && cp -r frontend/dist/* /var/www/live_commerce/
    sudo install -d -o "$USER" /var/www/media-files
    [ -f /var/www/media-files/sample.mp4 ] || ffmpeg -nostdin -loglevel error -f lavfi -i testsrc2=size=1280x720:rate=30 \
      -f lavfi -i sine=frequency=440 -t 180 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest /var/www/media-files/sample.mp4
    sudo cp infra/nginx/live_commerce.conf /etc/nginx/sites-available/live_commerce
    sudo ln -sf /etc/nginx/sites-available/live_commerce /etc/nginx/sites-enabled/live_commerce
    sudo rm -f /etc/nginx/sites-enabled/default
    sudo nginx -t -q && sudo systemctl reload nginx
    ;;
  media)
    sudo cp infra/systemd/lc-media.service /etc/systemd/system/
    sudo systemctl daemon-reload && sudo systemctl enable -q lc-media && sudo systemctl restart lc-media
    ;;
esac
echo "DEPLOY-OK $1"

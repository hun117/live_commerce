# 미니 라이브 커머스

방송 송출(WebRTC)·실시간 채팅·상품 고정·모의 구매가 어떻게 맞물리는지 직접 만들어 보는 1인 연습 프로젝트입니다.
관리자가 브라우저에서 웹캠으로 방송하면, 시청자는 다른 브라우저에서 영상을 보며 채팅하고 고정된 상품을 바로 구매할 수 있습니다.
채팅·입장·클릭·주문 같은 이벤트는 나중에 Kafka·Spark로 옮길 수 있는 형태로 저장합니다.

## 화면

### 시청자

| 홈 | 라이브 시청 |
|---|---|
| ![홈](docs/screenshots/viewer/1-home-pc.png) | ![라이브 시청](docs/screenshots/viewer/2-live-pc.png) |

| 모바일 홈 | 모바일 시청 | 방송 상품 |
|---|---|---|
| <img src="docs/screenshots/viewer/5-home-mobile.png" width="240"> | <img src="docs/screenshots/viewer/3-live-mobile.png" width="240"> | <img src="docs/screenshots/viewer/4-products-mobile.png" width="240"> |

- **홈**: 지금 라이브·라이브 예고·다시보기 방송 카드
- **라이브 시청**: 영상 위 채팅, 지금 소개하는 상품과 바로 구매, 방송 상품 목록, 동시 시청자 수
- 종료된 방송은 같은 화면에서 녹화본을 다시보기로 재생하고, `/orders`에서 내 모의 주문을 볼 수 있습니다

### 관리자

| 방송 관리 | 상품 관리 |
|---|---|
| ![방송 관리](docs/screenshots/admin/a2-lives.png) | ![상품 관리](docs/screenshots/admin/a3-products.png) |

| 라이브 진행 | 지난 방송 리포트 |
|---|---|
| ![라이브 진행](docs/screenshots/admin/a4-studio.png) | ![리포트](docs/screenshots/admin/a5-report.png) |

- **방송 관리**: 방송 등록·수정, 영상 소스(카메라·MP4·목업 이미지), 판매 상품·홈 노출 지정
- **상품 관리**: 가격·재고·이미지
- **라이브 진행**: 카메라 송출 시작·종료, 상품 고정·해제, 채팅 보기, 실시간 지표(시청자·분당 채팅·상품 클릭·주문 수·금액)
- **리포트**: 순 시청자·최대 동시 시청자, 채팅 참여율, 구매 전환율, 분 단위 채팅·클릭·주문 그래프

### 카메라 송출 테스트 (WHIP → WHEP)

![송출 테스트](docs/screenshots/whip/whip-all.png)

관리자 스튜디오에서 송출한 영상을 시청자 화면에서 실시간으로 보고, 종료 뒤 다시보기로 재생한 모습입니다 (가상 카메라의 테스트 패턴).

## 구성

```
관리자 브라우저 ──WHIP──▶ MediaMTX ──WHEP──▶ 시청자 브라우저
       │                  │ 녹화(fMP4)·다시보기
       │                  │ 송출 인증·상태 훅
       ▼                  ▼
     nginx ──/api·/ws──▶ FastAPI ── SQLite (주문·채팅·event_log)
```

| 영역 | 기술 |
|---|---|
| 백엔드 | FastAPI, SQLAlchemy, SQLite, WebSocket(채팅·상품 고정·지표) |
| 프론트엔드 | Vue 3, Vue Router, Vite |
| 영상 | MediaMTX (WHIP 송출, WHEP 시청, fMP4 녹화·playback) |
| 인프라 | Ubuntu 24.04 VM 3대(api·web·media), nginx, systemd |

```
backend/app/    api(REST) · ws(WebSocket) · services · events · core
frontend/src/   pages/user · pages/admin · components · api(REST·WS·WHIP/WHEP)
infra/          nginx · mediamtx · systemd · 프로비저닝·배포 스크립트
intent/         기획 문서 (intent → spec → plan, 결정 기록 decisions.md)
```

## 실행

서버는 Ubuntu VM 세 대에서 돌도록 구성되어 있습니다 (자세한 내용은 [AGENTS.md](AGENTS.md)).

```bash
scripts/deploy.sh          # api·web·media VM에 배포
scripts/check.sh           # 배포 → pytest → 연결 확인, 성공하면 CHECK OK
```

로컬에서 화면만 볼 때:

```bash
# 백엔드 (http://localhost:8000)
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload

# 프론트엔드 (http://localhost:3000, /api는 8000으로 프록시)
cd frontend && npm install && npm run dev
```

- 관리자 비밀번호는 환경 변수 `ADMIN_PASSWORD`로 정합니다. 설정하지 않으면 개발용 기본값이 쓰이니 배포할 때는 꼭 바꾸세요.
- 카메라(`getUserMedia`)는 HTTPS 또는 localhost에서만 동작합니다.
- 영상 송출·시청은 MediaMTX가 있어야 하며, 없으면 목업 이미지 방송으로 화면을 확인할 수 있습니다.

## 범위 밖

실제 결제·배송·장바구니, Kafka·Spark 데이터 처리, 배포 자동화, 부하 테스트.

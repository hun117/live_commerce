# spec: 미니 라이브 커머스

- 근거: `intent.md` (같은 폴더)
- 상태: 초안 — intent.md의 Open questions가 정해지면 갱신

## 1. 페이지

### 이용자

| 경로 | 페이지 | 기능 |
|---|---|---|
| `/` | 홈 | 진행 중·예정·다시보기 방송 카드(썸네일, 제목, 상태, 대표 상품명·가격, 나머지 상품 수) |
| `/live/:id` | 라이브 시청 | 영상, 실시간 채팅, 현재 고정 상품(가격·재고·바로 구매), 방송 상품 전체 목록, 동시 시청자 수 |
| `/live/:id` (예정) | 방송 예정 | 시작 시각, 소개, 판매 예정 상품 |
| (`/live/:id`가 겸함) | 다시보기 | 종료된 방송은 같은 시청 화면에서 녹화 영상 재생, 상품 목록 (채팅 동기화는 확장) |
| `/orders` | 내 주문 | 모의 주문 내역 |

### 관리자 (`/admin`)

| 경로 | 페이지 | 기능 |
|---|---|---|
| `/admin/lives` | 방송 관리 | 방송 등록·수정, 영상 소스 선택(카메라/MP4/목업 이미지), 대표 상품·판매 상품 지정, 홈 노출 지정 |
| `/admin/products` | 상품 관리 | 상품 등록·수정, 가격·재고·이미지 |
| `/admin/lives/:id/studio` | 라이브 진행 | 카메라 미리보기, 방송 시작·종료, 채팅 보기, 상품 고정·해제, 실시간 지표(동시 시청자, 분당 채팅 수, 상품 클릭 수, 주문 수·금액) |
| `/admin/lives/:id/report` | 지난 방송 통계 | 최대 동시 시청자, 총 채팅 수, 상품별 클릭·주문, 시간대별 채팅·주문 그래프 |

## 2. 영상

MediaMTX를 처음부터 사용한다. 경로(Path)는 방송별 `live/{id}`.

| 기능 | 방식 | 비고 |
|---|---|---|
| 송출 | 관리자 브라우저 `getUserMedia` → `RTCPeerConnection` → `POST /live/{id}/whip` (`Authorization: Bearer <관리자 토큰>`) | 영상은 H.264 우선 (VP8은 녹화되지 않음) |
| 시청 | 시청자 브라우저 → `POST /live/{id}/whep` | 시청자 수만큼 MediaMTX가 전송 |
| 방송 상태 | MediaMTX 훅(`runOnAvailable`/`runOnUnavailable`)이 `POST /api/media/ready|notready`를 호출 | 송출 실패한 방송이 LIVE로 남지 않게. 훅은 lc-media IP에서만 받는다 |
| 송출 권한 | MediaMTX HTTP 인증이 FastAPI에 송출 허용 여부를 묻는다 | 관리자만 송출 |
| 녹화 | MediaMTX `record`(fMP4)로 저장 → 종료 시 `replay_url` = `/playback/get?path=live/{id}&start=..&duration=..` | |
| 대체 | 목업 이미지 슬라이드, MP4 사전 녹화(서버 시각 − 시작 시각부터 재생) | 카메라 없이 화면 개발·시연 |

모든 서버(FastAPI, 프론트, MediaMTX)는 Ubuntu VM에서 실행한다.

## 3. 데이터 모델 (초안)

- `product`(id, name, price, stock, image_url)
- `live`(id, title, description, status[SCHEDULED|LIVE|ENDED], source_type[CAMERA|MP4|MOCK], scheduled_at, started_at, ended_at, thumbnail_url, replay_url, featured_product_id, is_home_pick)
- `live_product`(live_id, product_id, sort_order)
- `pin_history`(live_id, product_id, pinned_at, unpinned_at)
- `chat_message`(id, live_id, session_id, nickname, text, created_at)
- `order`(id, live_id, product_id, session_id, nickname, quantity, amount, status[CREATED|CONFIRMED], created_at)
- `event_log`(event_id, event_type, live_id, occurred_at, session_id, product_id, order_id, pinned_product_id, payload JSON)
- 시청자 계정 없음: 브라우저마다 `session_id`(localStorage) + 닉네임. 관리자는 비밀번호 하나 (`X-Admin-Token` 헤더)

## 4. API (초안)

- REST: `GET /api/lives`, `GET /api/lives/{id}`, `POST/PUT /api/admin/lives`, `GET/POST/PUT /api/admin/products`,
  `POST /api/lives/{id}/orders`, `POST /api/admin/lives/{id}/start|end`, `POST /api/admin/lives/{id}/pin`,
  `GET /api/admin/lives/{id}/stats`, `GET /api/admin/lives/{id}/report`, `POST /api/lives/{id}/clicks`,
  `GET /api/orders?session_id=`, `POST /api/admin/login`, MediaMTX용 `POST /api/media/auth|ready|notready`
- WebSocket `/ws/lives/{id}?session_id&nickname[&role=admin]`: 하나의 연결에서 `type`으로 구분 —
  보냄 `chat` / 받음 `chat`, `pin`, `stock`, `status`, `viewer_count`, `stats`(관리자만).
  관리자는 연결 직후 첫 메시지로 `{"type":"auth","token":...}` (URL에 넣으면 접근 로그에 남는다), 틀리면 4401로 닫힘

## 5. 이벤트 (나중에 Kafka 토픽으로 옮길 형태)

공통 필드: `event_id`, `event_type`, `live_id`, `occurred_at`. 필요 시 `user_id`, `session_id`, `product_id`,
`order_id`, `pinned_product_id`(클릭 당시 고정 상품).

| 향후 토픽 | 이벤트 |
|---|---|
| live-chat | CHAT_SENT |
| live-viewer | LIVE_ENTER, LIVE_EXIT |
| live-product | PRODUCT_CLICKED |
| live-control | LIVE_STARTED, PRODUCT_PINNED, PRODUCT_UNPINNED, LIVE_ENDED |
| order-event | ORDER_CREATED, ORDER_CONFIRMED |

이번 범위에서는 `app/events`의 `emit()`이 DB `event_log` 테이블에 기록한다.
실시간 지표는 백엔드 메모리 집계로 계산해 WebSocket으로 관리자에게 보낸다. 나중에 `KafkaEventSink`로 교체.

## 6. 지표 기준

- 동시 시청자: 지금 열린 시청자 WebSocket 수 (관리자 제외). 리포트의 최대 동시 시청자는 LIVE_ENTER/EXIT 누적으로 계산
- 주문 수: CONFIRMED 주문 건수 (모의 주문은 생성 즉시 CONFIRMED), 구매자 수는 별도
- 분당 채팅 수: 최근 60초 CHAT_SENT 수

## 7. 범위 밖

Spark·Kafka·Elasticsearch·MongoDB, 실제 결제·배송·장바구니, 배포 자동화(Jenkins·HAProxy), 부하 테스트, 감성 분석

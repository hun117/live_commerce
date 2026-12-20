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
| `/replay/:id` | 다시보기 | 녹화 영상 재생, 상품 목록 (채팅 동기화는 확장) |
| `/orders` | 내 주문 | 모의 주문 내역 |

### 관리자 (`/admin`)

| 경로 | 페이지 | 기능 |
|---|---|---|
| `/admin/lives` | 방송 관리 | 방송 등록·수정, 영상 소스 선택(카메라/MP4/목업 이미지), 대표 상품·판매 상품 지정, 홈 노출 지정 |
| `/admin/products` | 상품 관리 | 상품 등록·수정, 가격·재고·이미지 |
| `/admin/lives/:id/studio` | 라이브 진행 | 카메라 미리보기, 방송 시작·종료, 채팅 보기, 상품 고정·해제, 실시간 지표(동시 시청자, 분당 채팅 수, 상품 클릭 수, 주문 수·금액) |
| `/admin/lives/:id/report` | 지난 방송 통계 | 최대 동시 시청자, 총 채팅 수, 상품별 클릭·주문, 시간대별 채팅·주문 그래프 |

## 2. 영상

| 단계 | 방식 | 비고 |
|---|---|---|
| A (기본) | 예제 확장: FastAPI WebSocket 시그널링으로 방송(room)별 1:N P2P. 진행자 브라우저가 시청자마다 `RTCPeerConnection`을 만든다 | 시청자 몇 명까지만. 예제의 "2명 제한"을 방(room)·피어 ID 라우팅으로 교체 |
| B | MediaMTX WHIP(송출)/WHEP(시청) | 프론트의 `StreamPublisher`/`StreamPlayer`만 교체하도록 인터페이스를 둔다 |
| 대체 | 목업 이미지 슬라이드, MP4 사전 녹화(서버 시각 − 시작 시각부터 재생) | 카메라 없이 화면 개발·시연 |

녹화: 단계 A에서는 진행자 브라우저 `MediaRecorder`로 webm을 저장해 업로드 → 다시보기에 사용.

## 3. 데이터 모델 (초안)

- `product`(id, name, price, stock, image_url)
- `live`(id, title, description, status[SCHEDULED|LIVE|ENDED], source_type[CAMERA|MP4|MOCK], scheduled_at, started_at, ended_at, thumbnail_url, replay_url, featured_product_id, is_home_pick)
- `live_product`(live_id, product_id, sort_order)
- `pin_history`(live_id, product_id, pinned_at, unpinned_at)
- `chat_message`(id, live_id, user_id, nickname, text, created_at)
- `order`(id, live_id, product_id, user_id, quantity, amount, status[CREATED|CONFIRMED], created_at)
- `user`(id, nickname, role[VIEWER|ADMIN])
- `event_log`(event_id, event_type, live_id, occurred_at, user_id, session_id, product_id, order_id, pinned_product_id, payload JSON)

## 4. API (초안)

- REST: `GET /api/lives`, `GET /api/lives/{id}`, `POST/PUT /api/admin/lives`, `GET/POST/PUT /api/admin/products`,
  `POST /api/lives/{id}/orders`, `POST /api/admin/lives/{id}/start|end`, `POST /api/admin/lives/{id}/pin`,
  `GET /api/admin/lives/{id}/stats`, `GET /api/admin/lives/{id}/report`
- WebSocket `/ws/lives/{id}`: 하나의 연결에서 `type`으로 구분 — `chat`, `pin`, `viewer_count`, `stats`,
  `signal`(offer/answer/candidate, `to`/`from` 피어 ID 포함)

## 5. 이벤트 (나중에 Kafka 토픽으로 옮길 형태)

공통 필드: `event_id`, `event_type`, `live_id`, `occurred_at`. 필요 시 `user_id`, `session_id`, `product_id`,
`order_id`, `pinned_product_id`(클릭 당시 고정 상품).

| 향후 토픽 | 이벤트 |
|---|---|
| live-chat | CHAT_SENT |
| live-viewer | LIVE_ENTER, LIVE_EXIT, LIVE_HEARTBEAT |
| live-product | PRODUCT_CLICKED |
| live-control | LIVE_STARTED, PRODUCT_PINNED, PRODUCT_UNPINNED, LIVE_ENDED |
| order-event | ORDER_CREATED, ORDER_CONFIRMED |

이번 범위에서는 `EventSink` 인터페이스 뒤에서 DB `event_log` 테이블(+선택적으로 JSONL 파일)에 기록한다.
실시간 지표는 백엔드 메모리 집계로 계산해 WebSocket으로 관리자에게 보낸다. 나중에 `KafkaEventSink`로 교체.

## 6. 지표 기준

- 동시 시청자: 최근 30초 안에 heartbeat를 보낸 세션 수
- 주문 수: CONFIRMED 주문 건수 (모의 주문은 생성 즉시 CONFIRMED), 구매자 수는 별도
- 분당 채팅 수: 최근 60초 CHAT_SENT 수

## 7. 범위 밖

Spark·Kafka·Elasticsearch·MongoDB, 실제 결제·배송·장바구니, 배포 자동화(Jenkins·HAProxy), 부하 테스트, 감성 분석

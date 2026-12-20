# plan: 미니 라이브 커머스 구현 순서

- 근거: `intent.md`, `spec.md`
- 진행 방식: 마일스톤마다 Claude Code **plan mode**로 세부 계획(바꿀 파일·순서·검증 테스트)을 세우고,
  승인한 내용을 이 문서의 해당 절에 덧붙인 뒤 구현한다. 계획이 바뀌면 같은 커밋에서 이 문서도 고친다.
- 완료 기준: 각 마일스톤의 "검증"을 `scripts/check.sh`(VM 배포 + pytest + 연결 확인, M0의 check.ps1을 대체) 또는 명시된 수동 절차로 통과

## M0. 기반 갖추기 — 완료 (2026-12-20)

- [x] `git init`, `.gitignore`(venv, node_modules, `*.db`, `.env*`, 업로드 파일), GitHub 저장소 연결
- [x] backend: FastAPI 앱 골격(`backend/app/main.py`), `GET /api/health`, pytest 1개
- [x] frontend: Vue 3 + Vite + Vue Router, 이용자(`/`)·관리자(`/admin`) 페이지, `/api` 프록시
- [x] `scripts/check.ps1`: `pytest` + `npm run build`, 실패 시 종료 코드 1 (실패 경로도 확인)
- [x] `AGENTS.md`(공용) + `CLAUDE.md`(불러오기)에 실행·검증 명령과 예상 출력 기록
- 변경: SQLAlchemy+SQLite는 M1(모델이 생길 때), Pinia는 상태 공유가 필요해질 때, lint는 보류 (decisions C-019, C-023)
- 검증: `scripts/check.ps1` → `CHECK OK`, 브라우저에서 홈 "서버 상태: ok"(프록시 경유)·관리자 화면 확인

## M1. 상품·방송 데이터와 홈 — 완료 (2026-12-21)

- [x] SQLAlchemy + SQLite 설정, 모델: product, live, live_product, user / 시드 데이터(`data/seed/`) + 목업 이미지(`frontend/public/mock/`)
- [x] `GET /api/lives`, `GET /api/lives/{id}`
- [x] 홈: 홈 상단 방송 1개, 진행 중·예정·다시보기 카드 / 방송 예정 화면
- 변경: user 테이블 없음. 닉네임·세션 ID는 브라우저 localStorage, 주문·채팅에 그대로 저장 (C-026)
- 검증: API 테스트, 홈 화면 스크린샷 확인

## M2. 관리자 방송·상품 관리 — 완료 (2026-12-21)

- [x] 상품 CRUD, 방송 CRUD(영상 소스, 대표 상품, 판매 상품, 홈 노출)
- [x] 관리자 접근 제한(간단한 비밀번호/토큰)
- 검증: CRUD API 테스트, 등록한 방송이 홈에 반영

## M3. 라이브 시청 (영상 없이) — 완료 (2026-12-21)

- [x] WebSocket `/ws/lives/{id}`: 채팅 브로드캐스트, 시청자 heartbeat·동시 시청자 수
- [x] 시청 페이지: 목업 이미지 슬라이드 플레이어, 채팅, 고정 상품, 상품 목록, 상세 패널
- [x] 모의 주문(재고 차감, 동시 주문 시 재고 음수 방지), 내 주문 페이지
- [x] `EventSink` + `event_log` 기록 (CHAT_SENT, LIVE_ENTER/EXIT, PRODUCT_CLICKED, ORDER_*)
- 변경: heartbeat 대신 열린 WebSocket 수로 동시 시청자 계산 (C-027). EventSink 클래스 대신 `emit()` 함수 하나 (C-011 변경)
- 검증: 브라우저 2개로 채팅·주문 확인, 재고 경합 테스트, 이벤트 스키마 테스트

## M4. 라이브 진행 (카메라 송출) — 완료 (2026-12-21)

- [x] MediaMTX 설정(`infra/mediamtx/mediamtx.yml`): 경로 `live/{id}`, 송출 권한(HTTP 인증 → FastAPI), 상태 훅
- [x] 스튜디오 송출: 예제의 카메라·`RTCPeerConnection` 코드로 WHIP 송출 / 시청 화면: WHEP 재생
- [x] 스튜디오: 카메라 미리보기, 방송 시작·종료(상태 LIVE/ENDED), 상품 고정·해제(pin_history), 채팅 보기
- [x] 실시간 지표 패널: 동시 시청자, 분당 채팅, 상품 클릭, 주문 수·금액
- [x] 비정상 종료 처리: 진행자 연결이 끊기면 일정 시간 후 상태 정리
- 변경: 송출이 끊기면 유예 없이 바로 ENDED (C-030)
- 검증: PC 브라우저 + 다른 브라우저(또는 다른 PC) 시청, 상품 고정이 시청 화면에 즉시 반영
- 결과: 브라우저 창(카메라 대신 canvas 스트림)으로 WHIP 송출 → 다른 탭 WHEP 시청·채팅·고정·주문이 스튜디오 지표에 실시간 반영

## M5. 다시보기와 지난 방송 통계 — 완료 (2026-12-21)

- [x] MediaMTX 녹화 파일 → `replay_url`
- [x] MP4 사전 녹화 방송 재생(서버 시각 기준 위치부터)
- [x] 다시보기 페이지, 지난 방송 리포트(event_log 집계 SQL, 간단한 그래프)
- 검증: 방송 1회 진행 후 다시보기 재생, 리포트 수치가 event_log와 일치
- 결과: 송출 중지 → ENDED → 녹화(H.264+Opus) 다시보기 재생 확인, 리포트 수치는 pytest로 확인

## 시청자 화면 개편

- 홈은 강조 방송 1개를 상단에 둔다. PC에서는 진행 중 방송의 세로 썸네일과 예고 시간표를 나란히 두고 다시보기를 그 아래에 둔다. 모바일은 라이브 → 예고 → 다시보기 순으로 배치한다.
- 시청 화면은 세로 영상 하단에 채팅과 고정 상품을 배치한다. 상품 목록·상세는 PC의 오른쪽 패널과 모바일 하단 시트를 사용한다. 다시보기에서는 영상 전체와 기본 재생 컨트롤을 표시한다.
- 내 주문은 시각, 상품, 수량, 금액을 주문 단위로 묶고 각 방송으로 돌아갈 수 있게 한다.
- 시청자 영역은 코발트와 연한 청색을 중심으로 구성하고, 방송 중 상태에만 분홍 계열을 쓴다. 기존 한글 시스템 글꼴을 유지한다. 이미지에는 기존 방송·상품 데이터를 사용하고 기본 목업 URL에만 상품 사진을 연결한다.
- 검증: Vite 빌드, `scripts/check.sh`, PC와 375px에서 홈·시청·내 주문 레이아웃 및 키보드 조작 확인.

## 이후 (이번 범위 밖)

- Nginx HTTPS로 다른 PC에서 접속 (`infra/nginx/`). 지금은 HTTP라 송출 토큰·관리자 비밀번호가 내부망에 평문
- WebSocket 자동 재연결 (지금은 끊기면 새로고침 안내)
- `KafkaEventSink` → Spark Structured Streaming → Elasticsearch
- Playwright E2E(`tests/e2e/`), Locust 부하 테스트, MariaDB 전환
- `REVIEW.md`, 검증 서브에이전트(`.claude/agents/verifier.md`), 정책 스킬(`.claude/skills/`), 훅

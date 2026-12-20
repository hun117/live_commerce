# intent: 미니 라이브 커머스 (1인 사전 프로젝트)

- 작성일: 2026-12-20
- 상태: 초안 (작성자 검토 후 커밋)
- 참고: `live-shopping-plan.md`(팀 기획 초안), `mediamtx-webrtc-guide.md`, `reference/webrtc-example/`

## Problem

팀 라이브 커머스 프로젝트를 시작하기 전에, 방송 송출·채팅·상품 고정·모의 구매가 실제로 어떻게
맞물리는지 혼자 작게 만들어 보며 감을 잡고 싶다. 특히 WebRTC 송출과 화면 흐름을 직접 구현해 보고,
나중에 붙일 데이터 처리(Kafka·Spark)를 위해 이벤트를 어떤 모양으로 남겨야 하는지 미리 확인하고 싶다.

## Proposed outcome

- 이용자 페이지(홈·라이브 시청·다시보기)와 관리자 페이지(방송 관리·상품 관리·라이브 진행·지난 방송 통계)가
  로컬에서 동작한다.
- 관리자가 웹캠으로 방송하면 다른 브라우저에서 시청하며 채팅하고, 고정된 상품을 모의 구매할 수 있다.
- 채팅·입장·클릭·주문·상품 고정 이벤트가 정해진 스키마로 저장되어, 이후 Kafka·Spark로 옮길 수 있다.

## Affected users and systems

- 이용자(시청자), 관리자(진행자 겸 상품 등록자) — 둘 다 나 자신이 테스트
- `reference/webrtc-example`의 FastAPI WebSocket 시그널링 + 브라우저 WebRTC 코드를 출발점으로 사용

## Constraints

- 1인, 로컬 PC(필요하면 Ubuntu VM)에서 실행
- 실제 카메라 방송은 동시에 1건
- 준비된 영상이 없으므로 목업 이미지·녹화본으로 시작
- 이번 범위에서 제외: Spark 데이터 처리, 실제 결제·배송·장바구니, 배포 자동화, 부하 테스트

## Open questions

- 프론트엔드를 처음부터 Vue로 할지, 예제처럼 정적 HTML로 시작할지 (기본안: Vue 3 + Vite)
- DB를 SQLite로 시작하고 MariaDB로 옮길지, 처음부터 MariaDB를 쓸지 (기본안: SQLite → MariaDB)
- 송출 방식: 예제를 확장한 P2P 1:N으로 먼저 할지, 처음부터 MediaMTX를 쓸지 (기본안: P2P 먼저 → MediaMTX)
- 로그인을 실제 구현할지, 닉네임 입력만으로 할지 (기본안: 닉네임 + 관리자 비밀번호 하나)

# decisions: Claude가 임의로 정한 것 (검토용 로그)

사용자가 정하지 않았는데 Claude가 고른 것을 기록한다. 확정된 결정이 아니라 **나중에 검토하기 위한 기록**이다.
사용자가 직접 정한 것은 맨 아래 "참고"에만 짧게 둔다.

- 검토 상태: `검토 전` → `유지` / `변경: <바꾼 내용>` / `폐기`
- 새 항목은 표 끝에 추가한다. 검토하면 상태만 바꾼다.

| ID | 날짜 | 영역 | Claude가 정한 것 | 근거 | 다른 선택지 | 검토 |
|---|---|---|---|---|---|---|
| C-001 | 12-20 | 구조 | `backend/app/{api,ws,core,models,schemas,events,services}` 레이어 구조 | 플레이북 예시(api·core·adapters·schemas)를 FastAPI 관례에 맞춤 | 단일 `main.py`에서 시작해 필요할 때 분리 | 검토 전 |
| C-002 | 12-20 | 구조 | `frontend/src/pages/{user,admin}` — 이용자·관리자를 Vue 앱 하나에 라우트로 분리 | 1인 로컬 프로젝트라 앱 두 개를 관리할 이유가 적음 | 팀 기획처럼 사용자·관리자 사이트 분리(Nginx 가상 호스트) | 검토 전 |
| C-003 | 12-20 | 구조 | webrtc 예제를 `reference/webrtc-example/`에 복사하고 수정 금지 | 원본을 보존하고 확장 코드와 비교하기 위해 | Downloads 경로를 참조만 함 | 검토 전 |
| C-004 | 12-20 | 문서 | 기능 폴더 이름 `intent/001-mini-live-commerce/`, 마일스톤 M0~M5 순서 | 플레이북의 intent/ 폴더 + 영상 없이 화면부터(M3) 만들고 카메라는 M4 | 카메라 송출을 먼저 검증 (팀 기획 2.6은 "초기에 별도 시험") | 검토 전 |
| C-005 | 12-20 | 프론트 | Vue 3 + Vite + Vue Router + Pinia | 팀 기획 기술 후보가 Vue, 연습 겸 | 예제처럼 정적 HTML + JS | 검토 전 |
| C-006 | 12-20 | DB | SQLite로 시작, SQLAlchemy로 나중에 MariaDB 전환 | 설치 없이 바로 시작, 1인 로컬 | 처음부터 MariaDB (팀 구성과 동일) | 검토 전 |
| C-007 | 12-20 | 영상 | 예제를 확장한 P2P 1:N 먼저, MediaMTX는 나중 | 예제 코드를 그대로 살릴 수 있고 서버 추가 없음 | 처음부터 MediaMTX WHIP/WHEP (시청자 수 제한 없음, 가이드 문서와 일치) | 검토 전 |
| C-008 | 12-20 | 영상 | `StreamPublisher`/`StreamPlayer` 인터페이스로 송출 방식 감춤 | P2P → MediaMTX 교체 대비 | 교체할 때 그때 고침 (ponytail 관점에선 "나중을 위한 코드") | 검토 전 |
| C-009 | 12-20 | 인증 | 시청자는 닉네임만, 관리자는 비밀번호 하나 | 로그인은 학습 목표가 아님 | 회원가입·로그인 구현 (팀 기획 화면에 포함) | 검토 전 |
| C-010 | 12-20 | 실시간 | 방송당 WebSocket 하나(`/ws/lives/{id}`)에 chat·pin·stats·signal을 `type`으로 구분 | 연결 하나로 관리가 단순 | 채팅용·시그널링용 연결 분리 | 검토 전 |
| C-011 | 12-20 | 데이터 | `EventSink` 인터페이스 뒤에서 DB `event_log` 테이블에 기록, 실시간 지표는 백엔드 메모리 집계 | Kafka 없이 시작하되 이벤트 모양은 팀 기획 토픽과 맞춤 | JSONL 파일만, 또는 처음부터 Kafka | 검토 전 |
| C-012 | 12-20 | 지표 | 동시 시청자 = 최근 30초 heartbeat, 분당 채팅 = 최근 60초, 모의 주문은 생성 즉시 CONFIRMED | 팀 기획 지표 기준을 단순한 숫자로 구체화 | heartbeat 주기·창 크기는 측정 후 조정 | 검토 전 |
| C-013 | 12-20 | 다시보기 | 진행자 브라우저 `MediaRecorder`로 webm 녹화 후 업로드 | P2P 구조에선 서버에 영상이 없어서 | MediaMTX 녹화 기능 (C-007을 바꾸면 자연스러움) | 검토 전 |
| C-014 | 12-20 | 검증 | 검증 명령을 `scripts/check.ps1` 하나로 (pytest + 프론트 빌드) | 플레이북 "실패 시 0이 아닌 종료 코드를 내는 단일 명령" | Makefile, npm script | 검토 전 |
| C-015 | 12-20 | 스킬 | frontend-design을 커밋 `41bbe19`로 고정, `.claude/skills/`·`.agents/skills/`에 같은 파일 복사 | 팀원 모두 같은 버전. 복사는 Windows에서 심볼릭 링크보다 안전 | `npx skills add`로 설치, 심볼릭 링크 하나만 둠 | 검토 전 |
| C-016 | 12-20 | 스킬 | ponytail을 Claude Code **프로젝트 범위**로 설치(`.claude/settings.json` 변경), 사용량 CSV 기록은 기본값(켜짐) 유지 | 팀원이 저장소를 열면 설치 안내가 뜸 | 사용자 범위 설치, 기록 끄기 | 검토 전 |
| C-017 | 12-20 | 문서 | 결정 기록을 기능 폴더 안 `decisions.md` 표로 | 기능 문서 옆이라 찾기 쉬움 | 루트 `docs/decisions/` ADR 폴더 | 검토 전 |
| C-018 | 12-20 | GitHub | 저장소 이름 `live_commerce`, **private**, 첫 커밋은 `main`에 두고 M0부터는 브랜치(`m0-foundation`)에서 작업 | 이름은 로컬 폴더와 같게. 공개 여부를 듣지 못해 안전한 쪽. 플레이북은 변경을 PR로 올림 | public, 모든 작업을 main에 직접 | 검토 전 |
| C-019 | 12-20 | 범위 | M0에서 SQLAlchemy·SQLite·Pinia를 빼고 쓰는 시점(M1·상태 공유)에 추가 | 아직 쓰는 코드가 없음 (ponytail: "나중을 위한 코드" 금지) | plan 원안대로 M0에 모두 설치 | 검토 전 |
| C-020 | 12-20 | 개발 환경 | 프론트 개발 서버 포트 3000 | 기본 5173이 이 PC의 Windows 예약 포트 범위(5141–5240)라 EACCES | 예약 범위를 바꾸기(관리자 권한 필요), 다른 포트 | 검토 전 |
| C-021 | 12-20 | 문서 | 안내를 `AGENTS.md`로 옮기고 `CLAUDE.md`는 `@AGENTS.md`만 | Codex는 AGENTS.md를, Claude Code는 CLAUDE.md를 읽음. 내용을 한 곳에 | 두 파일을 따로 관리 | 검토 전 |
| C-022 | 12-20 | 테스트 | 테스트 클라이언트 의존성으로 `httpx` 대신 `httpx2` | Starlette가 httpx 사용을 deprecated 경고 | httpx 유지하고 경고 무시 | 검토 전 |
| C-023 | 12-20 | 검증 | check.ps1에 lint(ESLint·ruff) 미포함 | 코드가 거의 없음. 규칙을 정할 때 추가 | M0부터 lint 포함 | 검토 전 |
| C-024 | 12-20 | 개발 환경 | Python 가상환경을 루트 `.venv`에 (Python 3.14) | 프로젝트 하나에 백엔드 하나 | `backend/.venv`, uv·poetry | 검토 전 |
| C-025 | 12-20 | 개발 도구 | vmware-mcp를 커밋 `5b4f4c2` 고정, `%USERPROFILE%\mcp\` 전용 venv에 설치, MCP SDK를 `<2`로 고정, Claude Code는 **사용자 범위**·Codex는 전역 등록, vmrest 계정은 등록하지 않음 | 프로젝트 의존성과 분리. SDK 2.x에서 서버가 시작조차 안 됨(`list_tools` 없음). VM 경로가 PC마다 달라 프로젝트 범위에 부적합. 비밀번호는 사용자가 직접 넣어야 함 | 프로젝트 `.venv`에 설치, 코드를 SDK 2.x에 맞게 수정, 프로젝트 범위 등록 | 검토 전 |

## 참고: 사용자가 정한 것

- Spark 데이터 처리는 나중에, 서비스 페이지 먼저 / AI-native SDLC 플레이북 구조 / 디자인 스킬 frontend-design / 코드 길이 제어 ponytail (Claude Code·Codex 모두 지원 조건)

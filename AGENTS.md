# live_commerce (미니 라이브 커머스)

1인 사전 프로젝트. Claude Code·Codex 공용 안내 파일(`CLAUDE.md`는 이 파일을 불러온다). 방송 송출(WebRTC)·채팅·상품 고정·모의 구매 화면을 만든다. Spark 데이터 처리는 나중에.

## 작업 흐름

- 큰 변경: `intent/<번호>-<이름>/intent.md` → `spec.md` → `plan.md` 순서. 구현 전 plan mode로 계획을 세우고 plan.md에 반영.
- 사용자가 정하지 않은 것(기술·라이브러리·구조·수치·범위)을 에이전트(Claude·Codex)가 골랐다면, 같은 작업 안에서 같은 폴더 `decisions.md` 표에 한 줄 추가한다: 정한 것·근거·다른 선택지·`검토 전`. 사용자의 검토용 기록이다.
- 작은 변경: 바로 구현하고 검증.
- 현재 작업: `intent/001-mini-live-commerce/` (plan.md의 마일스톤 순서)

## 구조

- `backend/app/` FastAPI — `api/`(REST), `ws/`(채팅·시그널링 WebSocket), `models/`(DB), `schemas/`(Pydantic·이벤트 스키마), `services/`(도메인 로직), `events/`(EventSink; 나중에 Kafka), `core/`(설정)
- `frontend/src/` Vue 3 — `pages/user/`, `pages/admin/`, `components/`, `api/`, `stores/`, `router/`
- `reference/webrtc-example/` 원본 예제. **수정하지 않는다** (참고용)
- `data/seed/` 시드 데이터, `frontend/public/mock/` 목업 이미지, `tests/e2e/` E2E, `infra/` Nginx·MediaMTX 설정

## 명령

- 처음 설치: `python -m venv .venv` → `.venv\Scripts\python -m pip install -r backend/requirements.txt` → `cd frontend; npm install`
- 백엔드 실행: `cd backend; ..\.venv\Scripts\python -m uvicorn app.main:app --reload` (http://localhost:8000)
- 프론트 실행: `cd frontend; npm run dev` (http://localhost:3000, `/api`는 8000으로 프록시. 5173은 이 PC의 Windows 예약 포트라 사용 불가)
- 검증: `powershell -ExecutionPolicy Bypass -File scripts/check.ps1` — pytest + 프론트 빌드. 성공 시 마지막 줄 `CHECK OK`, 실패 시 `CHECK FAILED (...)`와 종료 코드 1. 완료 보고 전에 반드시 실행하고 출력 확인

## 스킬

- `frontend-design` — anthropics/skills @ `41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f`. UI를 새로 만들거나 바꿀 때 사용.
  Claude Code용 `.claude/skills/`, Codex용 `.agents/skills/`에 같은 파일을 둔다. 갱신할 때는 두 곳을 함께 바꾼다.
- `ponytail` 플러그인 (DietrichGebert/ponytail v5.4.0) — 요청하지 않은 추상화를 막고 가장 짧은 해법을 쓰게 한다. 훅에 node 필요.
  - Claude Code: `.claude/settings.json`에 프로젝트 범위로 등록됨. 새 세션에서 설치 안내를 따른다.
  - Codex: 각자 `codex plugin marketplace add DietrichGebert/ponytail` → `codex plugin add ponytail@ponytail` → `codex`에서 `/hooks`로 훅 2개 승인.
- `vmware-mcp` MCP 서버 (ZacharyZcR/vmware-mcp @ `5b4f4c2`, 사용자별 설치, 저장소 밖) — VMware Workstation VM 전원·스냅샷·게스트 명령.
  - 설치: `%USERPROFILE%\mcp\vmware-mcp`에 clone → 전용 `.venv`에 `pip install .` + `pip install "mcp>=1,<2"` (MCP SDK 2.x와 호환 안 됨)
  - 등록: `claude mcp add --scope user` / `codex mcp add`, 환경 변수 `VMRUN_PATH`·`VMCLI_PATH`를 `C:\Program Files\VMware\VMware Workstation\`로 (코드 기본값은 `(x86)` 경로라 틀림)
  - REST API 도구(`vm_list` 등)는 `vmrest.exe -C`로 계정을 만들고 `vmrest.exe`를 띄운 뒤 `VMWARE_USERNAME`·`VMWARE_PASSWORD`를 각자 등록해야 동작
  - VM 삭제·스냅샷 삭제 도구도 있다. 도구 호출 승인을 끄지 않는다.

## 규칙

- 테스트가 실패하면 테스트가 아니라 코드를 고친다.
- 모든 이벤트에 `event_id`, `event_type`, `live_id`, `occurred_at`을 넣는다 (`spec.md` 5절).
- 영상 송출은 `StreamPublisher`/`StreamPlayer` 인터페이스 뒤에 둔다 (P2P → MediaMTX 교체 대비).

## Claude가 자주 틀리는 것

- (반복되는 실수가 생기면 여기에 추가)

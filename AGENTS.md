# live_commerce (미니 라이브 커머스)

1인 사전 프로젝트. Claude Code·Codex 공용 안내 파일(`CLAUDE.md`는 이 파일을 불러온다). 방송 송출(WebRTC)·채팅·상품 고정·모의 구매 화면을 만든다. Spark 데이터 처리는 나중에.

## 작업 흐름

- 큰 변경: `intent/<번호>-<이름>/intent.md` → `spec.md` → `plan.md` 순서. 구현 전 plan mode로 계획을 세우고 plan.md에 반영.
- 사용자가 정하지 않은 것(기술·라이브러리·구조·수치·범위)을 에이전트(Claude·Codex)가 골랐다면, 같은 작업 안에서 같은 폴더 `decisions.md` 표에 한 줄 추가한다: 정한 것·근거·다른 선택지·`검토 전`. 사용자의 검토용 기록이다.
- 작은 변경: 바로 구현하고 검증.
- 현재 작업: `intent/001-mini-live-commerce/` (plan.md의 마일스톤 순서)

## 구조

- `backend/app/` FastAPI — `api/`(REST), `ws/`(채팅·시그널링 WebSocket), `models/`(DB), `schemas/`(Pydantic·이벤트 스키마), `services/`(도메인 로직), `events/`(EventSink; 나중에 Kafka), `core/`(설정)
- `frontend/src/` Vue 3 — `pages/user/`, `pages/admin/`, `components/`, `api/`(REST·WebSocket·WHIP/WHEP), `router/`
- `reference/webrtc-example/` 원본 예제. **수정하지 않는다** (참고용)
- `data/seed/` 시드 데이터, `frontend/public/mock/` 목업 이미지, `tests/e2e/` E2E, `infra/` Nginx·MediaMTX 설정

## 명령

모든 명령은 Git Bash에서 저장소 루트 기준. 서버는 VM에서만 돈다 (아래 "VM" 절).

- 검증: `scripts/check.sh` — 세 VM에 배포 → lc-api에서 pytest → web·api·MediaMTX 연결 확인. 성공 시 마지막 줄 `CHECK OK`, 실패하면 종료 코드 1. 완료 보고 전에 반드시 실행하고 출력 확인
- 배포만: `scripts/deploy.sh [api] [web] [media]` (인자가 없으면 셋 다). 작업 폴더의 파일(커밋 안 된 것 포함, `.gitignore` 대상 제외)을 올린다
- 빠른 로컬 테스트(선택): `cd backend; ..\.venv\Scripts\python -m pytest -q` (Windows `.venv`, 최종 확인은 check.sh)
- 브라우저 확인: `ssh -i ~/.ssh/live_commerce_vm -N -L 8080:127.0.0.1:80 test@100.100.100.112` 후 http://localhost:8080
  (카메라 `getUserMedia`는 HTTPS나 localhost에서만 동작해서 터널로 연다). 관리자 비밀번호는 `/etc/live_commerce/api.env`

## VM

`D:\VMware\Ubuntu 64-bit.ova`에서 만든 Ubuntu 24.04 VM 3대. 모두 사용자 `test`, 키 `~/.ssh/live_commerce_vm`, 비밀번호 없는 sudo.

| VM | IP | 역할 | 서비스 |
|---|---|---|---|
| lc-api | 100.100.100.111 | FastAPI :8000, SQLite `/var/lib/live_commerce/` | `lc-api` (systemd) |
| lc-web | 100.100.100.112 | nginx :80 — 프론트 빌드, `/api`·`/ws`→api, `/media`·`/playback`→media | `nginx` |
| lc-media | 100.100.100.113 | MediaMTX — WHIP/WHEP :8889, ICE UDP :8189, 다시보기 :9996, API :9997 | `lc-media` (systemd) |

- 설정 파일: `infra/` (`provision.sh` 패키지 설치, `deploy-remote.sh` 역할별 배포, `systemd/`, `nginx/`, `mediamtx/`, `api.env.example`)
- 새 VM: 기본 VM `live-commerce`의 스냅샷 `base-authorized`에서 연결 복제 → netplan 고정 IP·hostname 변경 → `ssh test@<ip> 'sudo bash -s <역할>' < infra/provision.sh`
- VM 전원·스냅샷은 `vmware-mcp`로. 로그: `ssh test@<ip> 'sudo journalctl -u lc-api -n 50'`
- 자동 업데이트(apt-daily)는 꺼 두었다. 켜 두면 테스트 중에 nginx 등이 재시작돼 WebSocket이 끊긴다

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
- 영상은 MediaMTX로만 송출(WHIP)·시청(WHEP)한다. 경로는 `live/{방송 ID}`.
- 서버(FastAPI·프론트·MediaMTX)와 테스트는 Ubuntu VM에서 실행한다 (아래 "VM" 절).

## Claude가 자주 틀리는 것

- (반복되는 실수가 생기면 여기에 추가)

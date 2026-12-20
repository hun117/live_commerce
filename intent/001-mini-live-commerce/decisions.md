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
| C-007 | 12-20 | 영상 | 예제를 확장한 P2P 1:N 먼저, MediaMTX는 나중 | 예제 코드를 그대로 살릴 수 있고 서버 추가 없음 | 처음부터 MediaMTX WHIP/WHEP (시청자 수 제한 없음, 가이드 문서와 일치) | 변경: 처음부터 MediaMTX (12-20 사용자 결정) |
| C-008 | 12-20 | 영상 | `StreamPublisher`/`StreamPlayer` 인터페이스로 송출 방식 감춤 | P2P → MediaMTX 교체 대비 | 교체할 때 그때 고침 (ponytail 관점에선 "나중을 위한 코드") | 폐기 (C-007 변경으로 교체할 송출 방식이 없음) |
| C-009 | 12-20 | 인증 | 시청자는 닉네임만, 관리자는 비밀번호 하나 | 로그인은 학습 목표가 아님 | 회원가입·로그인 구현 (팀 기획 화면에 포함) | 검토 전 |
| C-010 | 12-20 | 실시간 | 방송당 WebSocket 하나(`/ws/lives/{id}`)에 chat·pin·stats·signal을 `type`으로 구분 | 연결 하나로 관리가 단순 | 채팅용·시그널링용 연결 분리 | 변경: `signal` 타입 제외, chat·pin·stats만 (C-007 결과) |
| C-011 | 12-20 | 데이터 | `EventSink` 인터페이스 뒤에서 DB `event_log` 테이블에 기록, 실시간 지표는 백엔드 메모리 집계 | Kafka 없이 시작하되 이벤트 모양은 팀 기획 토픽과 맞춤 | JSONL 파일만, 또는 처음부터 Kafka | 변경: 인터페이스 없이 `emit()` 함수 하나, 지표는 DB 집계 (12-21, Kafka 붙일 때 교체) |
| C-012 | 12-20 | 지표 | 동시 시청자 = 최근 30초 heartbeat, 분당 채팅 = 최근 60초, 모의 주문은 생성 즉시 CONFIRMED | 팀 기획 지표 기준을 단순한 숫자로 구체화 | heartbeat 주기·창 크기는 측정 후 조정 | 검토 전 |
| C-013 | 12-20 | 다시보기 | 진행자 브라우저 `MediaRecorder`로 webm 녹화 후 업로드 | P2P 구조에선 서버에 영상이 없어서 | MediaMTX 녹화 기능 (C-007을 바꾸면 자연스러움) | 변경: MediaMTX 녹화 (C-007 결과) |
| C-014 | 12-20 | 검증 | 검증 명령을 `scripts/check.ps1` 하나로 (pytest + 프론트 빌드) | 플레이북 "실패 시 0이 아닌 종료 코드를 내는 단일 명령" | Makefile, npm script | 변경: `scripts/check.sh` (VM 배포 + pytest + 연결 확인, 12-21) |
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
| C-026 | 12-21 | 데이터 | user 테이블을 만들지 않음. 시청자는 localStorage의 session_id+닉네임, 관리자는 비밀번호 하나 | spec의 닉네임 로그인(C-009)이면 계정 정보가 닉네임뿐이라 테이블이 할 일이 없음 | user 테이블 + 닉네임 가입 | 검토 전 |
| C-027 | 12-21 | 지표 | 동시 시청자 = 열린 WebSocket 수 (heartbeat 없음) | 연결이 끊기면 서버가 바로 알아서 heartbeat가 하는 일을 대신함. 이벤트도 ENTER/EXIT만 | 30초 heartbeat (spec 원안) | 검토 전 |
| C-028 | 12-21 | 보안 | 관리자 인증: `X-Admin-Token` 헤더(REST), WS 첫 메시지(auth), WHIP `Authorization: Bearer` → MediaMTX HTTP 인증이 FastAPI에 확인 | 처음엔 URL 쿼리로 넣었다가 nginx·uvicorn 접근 로그에 비밀번호가 남는 것을 보고 바꿈 | 쿼리 토큰, 세션 쿠키, JWT | 검토 전 |
| C-029 | 12-21 | 보안 | MediaMTX 훅(`/api/media/ready·notready`)은 `MEDIA_HOOK_HOSTS`(lc-media IP)에서 온 요청만 받음 | 누구나 호출하면 방송 상태를 바꿀 수 있음 | 공유 비밀 헤더, 훅 대신 MediaMTX API 폴링 | 검토 전 |
| C-030 | 12-21 | 영상 | 송출이 끊기면(`runOnUnavailable`) 유예 없이 바로 ENDED + 녹화 구간으로 `replay_url` 생성 | 가장 단순함. 코드에 shortcut 주석 | 30초 유예 후 종료, 수동 종료만 | 검토 전 |
| C-031 | 12-21 | 영상 | WHIP 송출 시 H.264를 먼저 고름(`setCodecPreferences`) | 크롬 기본 VP8은 MediaMTX fMP4 녹화에서 빠져 다시보기가 소리만 남는 것을 확인 | VP9, 서버에서 트랜스코딩 | 검토 전 |
| C-032 | 12-21 | 영상 | MP4 사전 녹화는 `(지금 − 시작 시각) % 영상 길이` 위치부터 반복 재생, 목업은 4초 간격 이미지·가격 슬라이드 | 시청자 모두 같은 장면. 영상보다 방송이 길어도 화면이 멈추지 않음 | 영상 끝나면 자동 종료 | 검토 전 |
| C-033 | 12-21 | 인프라 | VM 3대: OVA를 ovftool로 가져와 기본 VM 스냅샷 `base-authorized`(키·sudo 등록, machine-id 비움)에서 연결 복제, 고정 IP .111/.112/.113, 각 1 vCPU·2GB | 복제가 빠르고 디스크를 적게 씀. vmware-mcp의 CPU·메모리 변경 도구가 vmcli 인자 오류로 실패해 기본값 유지 | 전체 복제, DHCP, vmx 직접 수정으로 사양 증설 | 검토 전 |
| C-034 | 12-21 | 인프라 | 비밀번호 없는 sudo(`/etc/sudoers.d/90-live-commerce`)와 SSH 키 로그인 | 배포·검증 스크립트가 사람 입력 없이 돌아야 함. 테스트 VM 한정 | 매번 비밀번호 입력, 배포 전용 계정 | 검토 전 |
| C-035 | 12-21 | 인프라 | 배포는 git ls-files 목록을 tar로 ssh 전송 → VM에서 역할별 스크립트 (`scripts/deploy.sh`, `infra/deploy-remote.sh`), 서비스는 systemd | 커밋 전 코드도 바로 VM에서 검증 가능. 도구 추가 없음 | VM에서 git pull, Ansible, Docker | 검토 전 |
| C-036 | 12-21 | 인프라 | 버전 고정: Node v26.15.1(공식 tarball, `libatomic1` 필요), MediaMTX v1.22.1, 쓰지 않는 RTMP·HLS·SRT·MoQ는 끔, RTSP는 ffmpeg 테스트용으로 켬 | Ubuntu apt의 Node가 Vite 8에 너무 오래됨. 기능을 줄이면 열린 포트도 줄어듦 | NodeSource apt, nvm, MediaMTX 기본 설정 | 검토 전 |
| C-037 | 12-21 | 인프라 | 테스트 VM의 자동 업데이트 타이머(apt-daily) 끔 | 테스트 중 unattended-upgrades가 nginx를 재시작해 WebSocket이 끊긴 것을 확인 | 켜 두고 재연결 로직 추가, 업데이트 시간대 지정 | 검토 전 |
| C-038 | 12-21 | 개발 환경 | 브라우저 확인은 SSH 터널 `localhost:8080 → lc-web:80` | `getUserMedia`는 보안 컨텍스트(HTTPS·localhost)에서만 동작. HTTPS 설정은 범위 밖(plan 이후) | 자체 서명 HTTPS, 크롬 플래그로 HTTP 허용 | 검토 전 |
| C-039 | 12-21 | 화면 | 디자인 방향: 홈쇼핑 방송 화면 문법 — 남색 잉크(#1b1f3b)·방송 중 빨강(#e5243b)·가격 자막 노랑(#ffd23f), 영상 위 하단 자막에 상품명·가격, 깜빡이는 탈리 램프 | 이 서비스에서만 나오는 요소(방송 자막·ON AIR 표시)에 개성을 몰아주고 나머지는 차분하게 | 일반 쇼핑몰 카드 UI, 어두운 방송 UI | 변경: 사용자 요청으로 네이버 쇼핑라이브 화면 구성 참고 (C-041) |
| C-040 | 12-21 | 화면 | Pinia 없이 페이지별 상태, 라우트 지연 로딩, 리포트 그래프는 라이브러리 없이 CSS 막대(지표별 작은 차트 3개 + 표 보기) | 페이지 사이에 공유할 상태가 관리자 토큰뿐(localStorage). 단위가 다른 지표를 한 축에 섞지 않음 | Pinia, Chart.js | 검토 전 |
| C-041 | 12-21 | 화면 | 네이버 쇼핑라이브의 화면 구성만 참고: 세로 9:16 플레이어, 영상 위 채팅·고정 상품 카드·채팅 입력, 상품 목록은 PC 오른쪽 패널·모바일 하단 시트, 홈은 세로 썸네일 카드(지금 라이브·라이브 예고·다시보기). 다시보기 페이지는 시청 화면에 합침. 네이버 로고·이름·초록 브랜드 색은 쓰지 않고 흰 바탕 + 라이브 빨강(#f2274c) | 사용자 요청(참고해서 다시). 남의 브랜드로 오인될 요소는 뺌. 가로 송출 영상은 가운데를 잘라 세로로 채움 | 가로 플레이어 유지, 브랜드 색까지 따라 하기, 송출 자체를 세로로 | 검토 전 |
| C-042 | 12-21 | 화면 | 코발트(#293bc7)·연한 청색(#e9edff)의 시청자 화면. 상단 방송에 대표 상품 사진을 쓰고, 진행 중인 방송 옆에 예고 시간표를 배치. 시청 중에는 세로 영상 위 채팅과 고정 상품을 표시하고, 모바일 상품 시트에는 네이티브 대화상자를 사용. 기본 목업 URL에만 생성한 상품 사진을 연결 | 홈에서 시청 가능 여부와 시작 시각을 빠르게 확인하고, 영상 위에서 바로 채팅·상품 탐색 가능. 모바일 상품 시트의 키보드 포커스와 Esc 동작을 브라우저가 처리 | 방송 상태별 가로 목록, 영상 아래 채팅, 별도 상품 페이지 | 검토 전 |
| C-043 | 12-21 | 화면 | 사용자 결정으로 Codex 디자인(C-042)을 채택하고 홈 추천 방송 배너만 Claude 방식(썸네일을 흐려 깐 배경 + 세로 썸네일)으로 교체, 상품 사진은 Codex가 만든 이미지 유지. 시청 화면 플레이어 `overflow: clip` | 플레이어가 `overflow: hidden`이면 주문 안내가 뜰 때 옆으로 스크롤돼 왼쪽이 잘리는 것을 1024px 창에서 확인 | Codex 배너 유지, 스크롤 원인 요소만 폭 제한 | 검토 전 |

## 참고: 사용자가 정한 것

- Spark 데이터 처리는 나중에, 서비스 페이지 먼저 / AI-native SDLC 플레이북 구조 / 디자인 스킬 frontend-design / 코드 길이 제어 ponytail (Claude Code·Codex 모두 지원 조건)

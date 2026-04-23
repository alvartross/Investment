# 투자 프로젝트 작업 규칙

이 파일은 `c:\apps\$ 투자\` 작업 디렉터리에서 세션 시작 시 자동 로드됩니다.

---

## 🛡️ 운영 보호 규칙 (최우선)

**`git commit`, `git push`는 사용자의 명시적 승인 없이 절대 실행하지 않습니다.**

- 사용자가 "커밋해", "푸시해", "commit and push" 등 **명시적 지시**를 내릴 때만 실행
- 애매한 표현(예: "정리해", "저장해", "반영해")에서는 커밋·푸시를 **추측 실행 금지**
- 이 규칙은 `~/.claude/settings.json`의 `permissions.ask`에도 등록되어 있어 프롬프트로 한 번 더 보호됨
- 승인받아 진행한 후에도 추가 커밋이 필요하면 매번 재승인 받기

배경: 사용자가 명시적으로 요청. 2026-04-23.

---

## 🎯 핵심 원칙: 토큰 최소화 우선

Anthropic API 앱을 신규 구축하거나 기존 코드를 수정할 때, **작업 shape에
맞는 가장 저렴한 모델**을 기본값으로 선택합니다. 품질 부족이 관측되기
전까지는 상위 모델로 올리지 않습니다. "혹시 몰라서 Opus"는 금지.

---

## 📊 작업 shape별 모델 선택 매트릭스

| 작업 shape | 모델 | `effort` | `thinking` |
|---|---|---|---|
| 분류, 단답 추출, yes/no, 라벨링, 정규식/포맷 변환 | `claude-haiku-4-5` | `low` | `{"type": "disabled"}` |
| 요약(<5K 출력), 번역, 간단 재작성, FAQ 응답 | `claude-haiku-4-5` | `medium` | `{"type": "disabled"}` |
| 구조화 데이터 추출(JSON), 문서 정리, 중간 난도 Q&A | `claude-haiku-4-5` | `medium` | `{"type": "adaptive"}` |
| 코드 편집(맥락 충분), 문서 생성, 중간 난도 분석 | `claude-sonnet-4-6` | `medium` | `{"type": "adaptive"}` |
| 복잡한 다단계 추론, 설계 논의, 까다로운 코딩 | `claude-sonnet-4-6` | `high` | `{"type": "adaptive"}` |
| 서브에이전트(Explore, grep 위주 정찰) | `claude-haiku-4-5` | `medium` | `{"type": "disabled"}` |
| 장기 에이전트 루프, 깊은 추론, 새로운 문제 해결 | `claude-opus-4-7` | `high` | `{"type": "adaptive"}` |
| 미션 크리티컬 정확성(마이그레이션·보안·재무 합성) | `claude-opus-4-7` | `xhigh` | `{"type": "adaptive"}` |

**에스컬레이션 규칙**: 한 단계 아래 모델로 먼저 돌려보고 품질 부족이 확인된
**이후에만** 상위 모델로 올립니다. "Opus부터 시작해서 내리기"는 하지 않습니다.

---

## 💡 오케스트레이터 패턴 (fan-out 작업)

다중 독립 서브태스크(예: 여러 종목 시세 수집)와 최종 합성(전략 작성)이
섞인 작업은 쪼갭니다:

- **서브태스크(조회·파싱·추출)**: Haiku 4.5 병렬 호출
- **최종 합성(추론·판단·작성)**: Opus 4.7 1회 호출

단, **월간 예상 비용이 $10 미만인 소규모 작업은 쪼개지 않습니다** — 코드
복잡도와 실패 지점 증가가 절감액을 초과합니다. 측정 먼저, 최적화는 나중.

---

## 🗜️ 토큰 절감 필수 레버 (모든 Claude API 코드에 적용)

1. **Prompt caching**: 안정된 프리픽스(시스템 프롬프트, 도구 목록, 레퍼런스
   문서)에 `cache_control: {"type": "ephemeral"}` 설정. 2회차부터 입력 비용
   ~90% 절감. 타임스탬프·UUID를 캐시 영역 앞에 넣지 말 것.
2. **`effort` 하향**: `high` → `medium` → `low` 순으로 시도. 대부분
   작업은 `medium`이 비용·품질 균형점. `max`는 진짜 필요할 때만 (Opus 전용).
3. **`thinking: {"type": "disabled"}`**: 추론이 무의미한 단순 작업(분류,
   추출, 포맷 변환)에서 명시적으로 끄기. adaptive라도 thinking 토큰 비용 발생.
4. **`max_tokens` 현실화**: 분류는 256, 요약은 4K, 일반 생성은 16K. 무조건
   64K 잡으면 API 라운드트립 지연만 커지고 비용 절감은 없음(실제 생성분만
   과금되지만 잘못된 max_tokens로 timeout 발생할 수 있음).
5. **Batch API (50% 할인)**: 지연 허용되는 대량 작업(야간 일괄 분석 등)은
   `/v1/messages/batches` 사용. 실시간 작업은 불가.
6. **Streaming + `get_final_message()`**: `max_tokens > 16K`일 때 필수.
   non-streaming은 SDK HTTP timeout 위험.

---

## 🪟 Windows 환경 특화 규칙 (입문자 대상)

사용자는 코딩 입문자. 명령어·개념을 설명할 때 **유치원생 눈높이**로
단계 분할, 비유 활용, 각 단계의 "성공 신호" 명시.

### `.bat` 파일 작성 규칙

1. **`.bat` 파일 본문·메시지는 영어(ASCII)만 사용**. 한글을 `.bat` 안에 쓰면
   Windows cmd가 UTF-8을 CP949로 오독해서 한글 바이트 조각이 **명령어로 오인**되는
   에러가 폭주. 2026-04-23 실전 확인.
2. 한글 처리가 필요하면 `.bat`은 얇은 런처로 축소하고, 실제 로직은 **Python
   래퍼**(UTF-8 네이티브)에 위임. 예: `run_daily.bat` → `python run_daily.py`
3. 경로에 한글(`$ 투자`)이 포함된 경우, `.bat`의 `cd /d "%~dp0"`는 정상 작동하나,
   한글 **문자열을 echo하거나 변수로 사용하면 인코딩 이슈 재발**.
4. `start_server.bat` 같은 단순 런처는 영어 메시지로 충분. 사용자가 `.bat` 내용
   자체를 읽을 일은 거의 없음 — 더블클릭만 함.

### Python 3.14 + FastAPI + Starlette 1.0+

- **`TemplateResponse` 신규 시그니처**: `request`를 **첫 번째 위치 인자**로 전달.
  ```python
  # ✅ Starlette 1.0+
  return templates.TemplateResponse(request, "index.html", {"reports": ...})

  # ❌ 구식 (500 에러 발생)
  return templates.TemplateResponse("index.html", {"request": request, ...})
  ```
  구식으로 쓰면 `jinja2/utils.py`에서 `TypeError: cannot use 'tuple' as a dict key
  (unhashable type: 'dict')` 에러가 납니다. 2026-04-23 실전 확인.

- **UTF-8 출력**: 콘솔 print()에 한글·이모지가 들어가면 cp949 인코딩 에러.
  환경변수 `PYTHONUTF8=1` 또는 `python -X utf8` 플래그 사용.

---

## 🚫 안티패턴 (코드 리뷰 시 지적 대상)

- 단순 요약·분류·추출에 Opus 사용
- 안정된 시스템 프롬프트에 캐시 미적용
- `thinking` 적용했는데 `effort` 미지정(기본값 `high`로 암묵 비용 발생)
- `temperature=0` 결정론 의도(Opus 4.7에서는 400 에러, 다른 모델에서도
  결정론 보장 안 됨 — 프롬프트로 처리)
- `budget_tokens=N` 사용(Opus 4.7에서 400, 4.6/Sonnet 4.6에서 deprecated)
- `.bat` 파일에 한글 삽입 (CP949↔UTF-8 충돌로 실행 실패)
- Starlette 1.0+에서 구식 TemplateResponse 문법 사용 (500 에러)

---

## 🔧 신규 Claude API 앱 작성 시 체크리스트

- [ ] 작업 shape 분류 → 위 매트릭스에서 모델·effort·thinking 결정
- [ ] 시스템 프롬프트·도구 정의 안정화 → `cache_control` 배치
- [ ] `max_tokens`를 실제 필요한 출력 크기로 현실화
- [ ] 첫 구현은 Haiku 4.5에서 시작 → 품질 미흡 관측 후에만 상위 모델로
- [ ] 비용 추정: 1회 호출당 예상 토큰 × 단가 계산해서 주석으로 기록
- [ ] Max 구독으로 대체 가능한지 검토 (Claude Code `-p` 모드 + 파일시스템 저장).
      입문자 + 소규모 워크로드면 API 대신 Max 활용이 비용 0원

---

## 🎛️ 모델 가격표 (참고 · 2026-04-23 기준)

| 모델 | 입력 $/1M | 출력 $/1M | 컨텍스트 |
|---|---|---|---|
| Haiku 4.5 (`claude-haiku-4-5`) | $1.00 | $5.00 | 200K |
| Sonnet 4.6 (`claude-sonnet-4-6`) | $3.00 | $15.00 | 1M |
| Opus 4.6 (`claude-opus-4-6`) | $5.00 | $25.00 | 1M |
| Opus 4.7 (`claude-opus-4-7`) | $5.00 | $25.00 | 1M |

캐시 읽기는 기본가의 ~0.1×, 캐시 쓰기는 1.25× (5분 TTL) / 2× (1시간 TTL).

---

## 📁 현재 진행 중인 프로젝트

### `오주대.md` — 일일 주가 대응 전략 슬래시 커맨드
- 10개 고정 종목(뉴프렉스, 한솔테크닉스, 유니트론텍, 삼보모터스, 삼성전자,
  삼성전자우, HD현대중공업, 한온시스템, SK하이닉스, 삼성SDI)
- 사용자가 `/오주대` 입력 → Claude Code가 시세 fetch + 전략 작성
- 완성 후 반드시 `ojudae-server/reports/{YYYY-MM-DD}.md`에 Write 도구로 저장
- 데이터 소스: 한국경제 마켓(1차) · Google Finance / Investing.com(교차검증).
  **네이버 증권·KRX·카카오페이증권은 접근 차단됨 — 사용 금지**

### `ojudae-server/` — 로컬 웹 아카이브
- **아키텍처**: FastAPI + Jinja2 + 파일시스템(`reports/*.md`). 포트 8888
- **Anthropic API 미사용**: Claude Code Max 구독만 활용 ($200/월 기존 결제).
  `claude -p "..."` 비대화형 모드로 OAuth 인증 → Max 사용량 차감. **추가 과금 0원**
- **자동화 예정**: Windows Task Scheduler + `run_daily.bat` → `run_daily.py`
  (Python 래퍼로 UTF-8 한글 프롬프트 처리). 평일 16:05 KST 실행
- **상태** (2026-04-23): 서버 기동·수동 `/오주대` 정상 작동 확인. Task Scheduler
  자동 실행 등록은 다음 단계

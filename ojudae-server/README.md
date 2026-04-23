# 오주대 Server — MVP (Max 구독 버전)

로컬에서 매일 `/오주대` 보고서를 자동 생성하고 날짜별로 조회하는 개인용 서버.

- **결제**: Claude Max 구독만 사용 ($200/월). Anthropic API 별도 가입·추가 과금 **없음**.
- **자동 실행**: Claude Code의 print 모드(`claude -p`)를 Windows Task Scheduler로 매 평일 16:05 실행.
- **저장 방식**: `reports/YYYY-MM-DD.md` 파일 (SQLite 없이 파일시스템만 사용 — 단순)
- **웹 UI**: http://127.0.0.1:8888 (FastAPI + Jinja2)

---

## 📁 파일 구조

```
ojudae-server/
├── app.py             # FastAPI 웹 서버 (포트 8888)
├── run_daily.bat      # Task Scheduler 진입점 (Claude Code CLI 호출)
├── requirements.txt   # Python 의존성 (fastapi, uvicorn, jinja2, markdown)
├── .gitignore
├── README.md
├── reports/           # ← Claude Code가 자동으로 매일 파일 저장
│   ├── 2026-04-23.md
│   └── ...
├── templates/         # Jinja2 (base / index / detail)
├── static/style.css
└── logs/              # auto_run.log (자동 실행 로그)
```

---

## 🚀 초기 설정 (1회만)

### 1단계: Python 의존성 설치

PowerShell을 열고:

```powershell
cd "c:\apps\$ 투자\ojudae-server"

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2단계: Claude Code CLI 경로 확인

Task Scheduler가 `claude` 명령을 찾을 수 있어야 합니다. 아무 터미널에서:

```powershell
where claude
```

경로가 출력되면 OK. 안 나오면 Claude Code를 재설치하거나 PATH 수정 필요.

### 3단계: 수동 테스트

먼저 Claude Code 창에서 직접 `/오주대`를 실행해 `reports/` 폴더에 파일이 생성되는지 확인:

```
/오주대
```

그러면 `reports\YYYY-MM-DD.md` 파일이 생성됩니다.

### 4단계: 웹 서버 실행

```powershell
cd "c:\apps\$ 투자\ojudae-server"
.venv\Scripts\activate
python app.py
```

브라우저에서 http://127.0.0.1:8888 접속 → 방금 생성된 보고서 확인.

---

## ⏰ 매일 자동 실행 등록 (Task Scheduler)

장 마감(15:30 KST) 후 16:05에 자동 실행하도록 등록:

```powershell
schtasks /Create /TN "OjudaeDaily" ^
  /TR "\"c:\apps\$ 투자\ojudae-server\run_daily.bat\"" ^
  /SC WEEKLY /D MON,TUE,WED,THU,FRI ^
  /ST 16:05 /F
```

**확인**:
```powershell
schtasks /Query /TN "OjudaeDaily" /V /FO LIST
```

**수동 실행 테스트** (즉시 한 번 돌려보기):
```powershell
schtasks /Run /TN "OjudaeDaily"
```

**삭제**:
```powershell
schtasks /Delete /TN "OjudaeDaily" /F
```

자동 실행 로그는 `logs\auto_run.log` 에 누적됩니다. 실행 실패 시 이 파일을 먼저 확인하세요.

---

## 🔄 일상 사용 흐름

1. **자동**: 매 평일 16:05에 `reports\YYYY-MM-DD.md` 자동 생성
2. **서버 기동**: PC 부팅 후 한 번만 `python app.py` 실행 (백그라운드 유지)
3. **조회**: 브라우저 북마크에 http://127.0.0.1:8888 저장 → 언제든 접속

### 서버를 백그라운드로 유지하려면

PowerShell에서 Start Menu에 바로가기를 만들어도 되고, 간단하게는 아래 명령:

```powershell
Start-Process -WindowStyle Hidden python -ArgumentList "app.py"
```

---

## 🧪 동작 원리

### 자동 실행 단계 (`run_daily.bat`가 실행될 때)

1. Task Scheduler가 `run_daily.bat` 호출
2. `.bat` 안에서 `claude -p "<프롬프트>" --dangerously-skip-permissions` 실행
3. Claude Code CLI가 저장된 OAuth 토큰으로 인증 (**Max 구독 활용**)
4. 프롬프트에 따라 `오주대.md` 스펙 읽고, 한국경제 시세 fetch, 보고서 작성
5. 보고서를 `reports\YYYY-MM-DD.md` 에 Write
6. 종료. 결과는 `logs\auto_run.log` 에 기록

### 웹 UI 동작

- `app.py`는 `reports/*.md` 파일들을 스캔해서 목록 표시
- 파일명(`YYYY-MM-DD`)을 날짜로 인식, 수정시간을 "저장 시각"으로 표시
- Markdown을 HTML로 변환해서 화면에 렌더링
- 별도 DB 없이 파일시스템만 사용 → 매우 단순, 백업은 `reports/` 폴더 복사만 하면 됨

---

## 💰 비용

| 항목 | 비용 |
|---|---|
| Claude Max 구독 (이미 결제 중) | $200/월 (고정) |
| Anthropic API 별도 가입 | **불필요** |
| 추가 월 비용 | **$0** |

하루 1회 생성 기준 Max 사용량 소비는 주간 한도 대비 1% 내외 예상 (실제 스크린샷: Weekly 23%).

---

## ❓ 문제 해결

**Q. `claude` 명령을 찾을 수 없다고 나와요**
A. `where claude` 로 경로 확인. 없으면 Claude Code 재설치. `run_daily.bat` 안의 `claude` 를 절대 경로로 바꿔도 됨.

**Q. 자동 생성이 안 돼요**
A. `logs\auto_run.log` 확인. Claude Code OAuth 토큰 만료 시 재로그인 필요 (수동으로 Claude Code 한 번 열기).

**Q. 웹 서버 접속이 안 돼요**
A. `python app.py` 실행 중인지, 포트 8888이 방화벽에 막혔는지 확인.

**Q. 같은 날 다시 생성하고 싶어요**
A. Claude Code 창에서 `/오주대` 다시 실행. 파일이 덮어쓰기 됩니다.

**Q. Max 구독 주간 한도가 소진되면 어떻게 되나요?**
A. 해당 주 자동 생성이 실패합니다. `logs\auto_run.log` 에 에러 기록됨. 다음 주 한도 리셋 후 복구.

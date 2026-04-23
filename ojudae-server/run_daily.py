"""Auto-generate today's 오주대 via Claude Code (Max subscription).

Called by `run_daily.bat` which is registered with Windows Task Scheduler.
Uses the user's saved Claude Code OAuth token, so token usage counts against
the Max subscription quota — NOT against Anthropic API billing.

Python handles UTF-8 natively, so the Korean prompt works without the
encoding issues that plague raw .bat files on Korean Windows.
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

SPEC_PATH = r"c:\apps\$ 투자\오주대.md"
REPORTS_DIR = r"c:\apps\$ 투자\ojudae-server\reports"
LOG_PATH = Path(__file__).parent / "logs" / "auto_run.log"

PROMPT = (
    f"'{SPEC_PATH}' 파일의 지침을 읽고 그 규칙대로 오늘(한국시간 Asia/Seoul 기준)의 "
    f"오주대 보고서를 작성해. 완성한 보고서를 반드시 Write 도구로 "
    f"'{REPORTS_DIR}\\{{오늘 YYYY-MM-DD}}.md' 경로에 저장해. "
    "저장 완료 후 'Saved: <경로>' 한 줄만 출력하고 종료."
)


def main() -> int:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as log:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(f"\n[{stamp}] starting ojudae daily run\n")
        log.flush()

        try:
            result = subprocess.run(
                ["claude", "-p", PROMPT, "--dangerously-skip-permissions"],
                stdout=log,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="replace",
                timeout=900,  # 15 minutes max
                shell=True,  # Windows needs shell=True to find 'claude' via PATH
            )
            exit_code = result.returncode
        except subprocess.TimeoutExpired:
            log.write("[error] timed out after 15 minutes\n")
            exit_code = 124
        except FileNotFoundError:
            log.write("[error] 'claude' command not found. Check PATH.\n")
            exit_code = 127
        except Exception as exc:
            log.write(f"[error] {type(exc).__name__}: {exc}\n")
            exit_code = 1

        end_stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(f"[{end_stamp}] finished with exit code {exit_code}\n")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

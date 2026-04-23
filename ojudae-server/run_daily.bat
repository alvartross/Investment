@echo off
REM ============================================================
REM Ojudae daily auto-generator (Max subscription, no API billing)
REM Thin launcher - Python wrapper handles the actual Claude call
REM (avoids .bat encoding issues with Korean text).
REM
REM Register with Windows Task Scheduler:
REM   schtasks /Create /TN "OjudaeDaily" ^
REM     /TR "\"c:\apps\$ <tuja>\ojudae-server\run_daily.bat\"" ^
REM     /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 16:05 /F
REM ============================================================

cd /d "%~dp0"
if not exist logs mkdir logs

call ".venv\Scripts\activate.bat"
python run_daily.py
exit /b %errorlevel%

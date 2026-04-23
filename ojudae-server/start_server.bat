@echo off
REM ============================================================
REM Ojudae Web Server Launcher
REM Double-click to start. Close window (or Ctrl+C) to stop.
REM ============================================================

title Ojudae Server (port 8888)
cd /d "%~dp0"

echo.
echo ================================================
echo   Ojudae server starting...
echo ================================================
echo   URL:   http://127.0.0.1:8888
echo   Stop:  Ctrl+C (twice) or close this window
echo ================================================
echo.

call ".venv\Scripts\activate.bat"
if errorlevel 1 goto venv_error

python app.py
goto server_end

:venv_error
echo.
echo [ERROR] Failed to activate virtual environment.
echo The .venv folder may be missing or corrupted.
echo.
echo First-time setup: open PowerShell and run:
echo    cd "%~dp0"
echo    python -m venv .venv
echo    .venv\Scripts\activate
echo    pip install -r requirements.txt
echo.
pause
exit /b 1

:server_end
echo.
echo ================================================
echo   Server stopped.
echo ================================================
pause

@echo off
setlocal enabledelayedexpansion
REM ─────────────────────────────────────────────────────────────────────────────
REM ewrlab-run.bat — Full smoke run for Windows
REM
REM Requires: Python, pip (playwright, pytest, pytest-html), ssh (Win10+ built-in)
REM
REM Part of:  https://github.com/AeolusUX/EWR-Lab-WooCommerce-Smoke-Test
REM Author:   EWR Lab (https://ewrlab.com)
REM Licence:  MIT
REM ─────────────────────────────────────────────────────────────────────────────

REM ── Load .env ──────────────────────────────────────────────────────────────
if not exist .env (
    echo EWRLAB ERROR: .env file not found. Copy .env.example to .env and fill in your values.
    exit /b 1
)
for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
    set "line=%%A"
    if not "!line:~0,1!"=="#" (
        set "%%A=%%B"
    )
)

REM ── Validate ───────────────────────────────────────────────────────────────
if "%EWRLAB_SSH_HOST%"=="" ( echo EWRLAB ERROR: EWRLAB_SSH_HOST not set & exit /b 1 )
if "%EWRLAB_SSH_PORT%"=="" ( echo EWRLAB ERROR: EWRLAB_SSH_PORT not set & exit /b 1 )
if "%EWRLAB_SSH_KEY%"=="" ( echo EWRLAB ERROR: EWRLAB_SSH_KEY not set & exit /b 1 )
if "%EWRLAB_REMOTE_WP_PATH%"=="" ( echo EWRLAB ERROR: EWRLAB_REMOTE_WP_PATH not set & exit /b 1 )

REM ── Timestamps ─────────────────────────────────────────────────────────────
if "%EWRLAB_SITE_SLUG%"=="" set "EWRLAB_SITE_SLUG=ewrlab"
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set "DT=%%I"
set "EWRLAB_TS=%DT:~0,4%%DT:~4,2%%DT:~6,2%-%DT:~8,2%%DT:~10,2%%DT:~12,2%"
set "EWRLAB_REPORT=%EWRLAB_SITE_SLUG%-%EWRLAB_TS%.html"
set "EWRLAB_SSH_JSON=ewrlab_ssh_results.json"

REM ── Activate venv ──────────────────────────────────────────────────────────
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat

echo.
echo === EWRLAB 1/2 : Remote WP-CLI health checks (via SSH) ===
echo.

REM ── Run SSH checks via Python helper ───────────────────────────────────────
python -c "from ewrlab_ssh_checks import ewrlab_run_ssh_checks; ewrlab_run_ssh_checks()"
if errorlevel 1 echo EWRLAB WARN: SSH checks had issues — continuing with browser tests.

echo.
echo === EWRLAB 2/2 : Browser smoke tests (local Playwright) ===
echo.

pytest ewrlab_test_smoke.py -v --tb=short --html="%EWRLAB_REPORT%" --self-contained-html

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║  EWRLAB COMPLETE                                           ║
echo ║  Report : %EWRLAB_REPORT%                                  ║
echo ╚══════════════════════════════════════════════════════════════╝

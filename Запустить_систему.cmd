@echo off
setlocal EnableExtensions

title IIS MAS Web - simple launcher

echo ============================================================
echo IIS MAS Web system - SIMPLE CMD launcher
echo ============================================================
echo.
echo This launcher does not use PowerShell bootstrap.
echo It uses the same simple logic as your previously working project.
echo.
cd /d "%~dp0"

echo Current folder:
echo %CD%
echo.

if not exist "app\launcher.py" (
    echo ERROR: app\launcher.py was not found.
    echo You probably started the script from the wrong folder or from inside an archive.
    echo Extract the whole archive first, then run this file from the IZ folder.
    echo.
    pause
    exit /b 1
)

if not exist "requirements.txt" (
    echo ERROR: requirements.txt was not found.
    echo.
    pause
    exit /b 1
)

if not exist "results" mkdir "results"
if not exist "results\diagnostics" mkdir "results\diagnostics"

set "LOG_FILE=results\diagnostics\simple_cmd_launch_log.txt"
echo [%date% %time%] Simple CMD launcher started > "%LOG_FILE%"
echo Folder: %CD% >> "%LOG_FILE%"

call :find_python

if not defined PY_CMD (
    echo.
    echo ERROR: Python was not found.
    echo.
    echo Install Python 3.10+ from python.org.
    echo IMPORTANT: enable "Add Python to PATH" during installation.
    echo Then close this window and run this file again.
    echo.
    echo If Python is already installed, run PYTHON_DIAGNOSTIC.cmd and send me a screenshot.
    echo.
    echo [%date% %time%] Python not found >> "%LOG_FILE%"
    pause
    exit /b 1
)

echo Python command:
echo %PY_CMD%
%PY_CMD% --version
echo Python command: %PY_CMD% >> "%LOG_FILE%"
%PY_CMD% --version >> "%LOG_FILE%" 2>&1
echo.

echo [1/4] Checking virtual environment...
if not exist ".venv\Scripts\python.exe" (
    echo Creating .venv...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: failed to create virtual environment.
        echo Try to move the project to a path without brackets or special symbols, for example D:\IIS_WEB\
        echo.
        echo [%date% %time%] venv creation failed >> "%LOG_FILE%"
        pause
        exit /b 1
    )
) else (
    echo .venv already exists.
)
echo [%date% %time%] venv OK >> "%LOG_FILE%"
echo.

echo [2/4] Installing/updating dependencies...
".venv\Scripts\python.exe" -m ensurepip --upgrade >nul 2>nul
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo WARNING: pip upgrade failed, trying to continue...
    echo [%date% %time%] pip upgrade warning >> "%LOG_FILE%"
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: dependencies were not installed.
    echo Check internet connection.
    echo.
    echo [%date% %time%] dependency installation failed >> "%LOG_FILE%"
    pause
    exit /b 1
)
echo [%date% %time%] requirements OK >> "%LOG_FILE%"
echo.

echo [3/4] Starting local web server...
echo.
echo Browser should open automatically.
echo If not, open manually:
echo http://127.0.0.1:8000
echo.
echo Keep this window open while using the system.
echo Press Ctrl+C to stop the server.
echo.
echo [%date% %time%] starting server >> "%LOG_FILE%"

".venv\Scripts\python.exe" -m app.launcher

echo.
echo [4/4] Server stopped.
echo [%date% %time%] server stopped with code %ERRORLEVEL% >> "%LOG_FILE%"
echo.
pause
exit /b 0


:find_python
set "PY_CMD="

echo Searching Python...
echo [%date% %time%] Searching Python >> "%LOG_FILE%"

where py >nul 2>nul
if not errorlevel 1 (
    py -3 --version >nul 2>nul
    if not errorlevel 1 (
        set "PY_CMD=py -3"
        goto :eof
    )
)

where python >nul 2>nul
if not errorlevel 1 (
    python --version >nul 2>nul
    if not errorlevel 1 (
        set "PY_CMD=python"
        goto :eof
    )
)

where python3 >nul 2>nul
if not errorlevel 1 (
    python3 --version >nul 2>nul
    if not errorlevel 1 (
        set "PY_CMD=python3"
        goto :eof
    )
)

if exist "tools\python\python.exe" (
    set PY_CMD="tools\python\python.exe"
    goto :eof
)

if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set PY_CMD="%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    goto :eof
)

if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PY_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto :eof
)

if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set PY_CMD="%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto :eof
)

if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" (
    set PY_CMD="%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    goto :eof
)

if exist "%ProgramFiles%\Python313\python.exe" (
    set PY_CMD="%ProgramFiles%\Python313\python.exe"
    goto :eof
)

if exist "%ProgramFiles%\Python312\python.exe" (
    set PY_CMD="%ProgramFiles%\Python312\python.exe"
    goto :eof
)

if exist "%ProgramFiles%\Python311\python.exe" (
    set PY_CMD="%ProgramFiles%\Python311\python.exe"
    goto :eof
)

if exist "%ProgramFiles%\Python310\python.exe" (
    set PY_CMD="%ProgramFiles%\Python310\python.exe"
    goto :eof
)

goto :eof

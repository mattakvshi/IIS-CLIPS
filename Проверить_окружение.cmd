@echo off
setlocal EnableExtensions

title IIS MAS Web - Python diagnostic

echo ============================================================
echo Python diagnostic
echo ============================================================
echo.
cd /d "%~dp0"

echo Current folder:
echo %CD%
echo.

echo Files:
if exist "app\launcher.py" (echo OK: app\launcher.py found) else (echo MISSING: app\launcher.py)
if exist "requirements.txt" (echo OK: requirements.txt found) else (echo MISSING: requirements.txt)
if exist ".venv\Scripts\python.exe" (echo OK: .venv python found) else (echo INFO: .venv python not found)
echo.

echo where py:
where py
echo errorlevel=%ERRORLEVEL%
echo.

echo where python:
where python
echo errorlevel=%ERRORLEVEL%
echo.

echo where python3:
where python3
echo errorlevel=%ERRORLEVEL%
echo.

echo Version checks:
py -3 --version
python --version
python3 --version
echo.

echo Common Python paths:
if exist "tools\python\python.exe" echo FOUND: %CD%\tools\python\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" echo FOUND: %LOCALAPPDATA%\Programs\Python\Python313\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" echo FOUND: %LOCALAPPDATA%\Programs\Python\Python312\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" echo FOUND: %LOCALAPPDATA%\Programs\Python\Python311\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" echo FOUND: %LOCALAPPDATA%\Programs\Python\Python310\python.exe
if exist "%ProgramFiles%\Python313\python.exe" echo FOUND: %ProgramFiles%\Python313\python.exe
if exist "%ProgramFiles%\Python312\python.exe" echo FOUND: %ProgramFiles%\Python312\python.exe
if exist "%ProgramFiles%\Python311\python.exe" echo FOUND: %ProgramFiles%\Python311\python.exe
if exist "%ProgramFiles%\Python310\python.exe" echo FOUND: %ProgramFiles%\Python310\python.exe
echo.

echo If launcher still fails, send me a screenshot of this window.
echo.
pause
exit /b 0

@echo off
setlocal
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

%PY% -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 (
    echo Python 3.10 or newer was not found.
    echo Download it from https://www.python.org/downloads/
    echo During setup, tick "Add python.exe to PATH", then run install.bat again.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment in .venv ...
    %PY% -m venv .venv
    if errorlevel 1 goto fail
)

set "TARGET=."
if /i "%~1"=="dev" set "TARGET=.[test]"

.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -e "%TARGET%"
if errorlevel 1 goto fail

echo.
echo Done. Start the game with play.bat
pause
exit /b 0

:fail
echo.
echo Installation failed. Read the messages above.
pause
exit /b 1

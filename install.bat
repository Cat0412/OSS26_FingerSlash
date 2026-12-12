@echo off
setlocal
cd /d "%~dp0"

set "LIB=libs\FingerReader"
where git >nul 2>nul || (
    echo Git is required: https://git-scm.com/
    pause
    exit /b 1
)
if /i "%~1"=="update-lib" (
    git submodule update --init --remote libs/FingerReader
    if errorlevel 1 goto fail
    git -C libs/FingerReader rev-parse HEAD> libs\FingerReader.commit
    echo Library moved to its latest main. Commit the new libs/FingerReader and libs/FingerReader.commit through a PR.
    exit /b 0
)
if not exist ".git" goto zip
for /f %%H in ('git rev-parse HEAD') do set "OLD=%%H"
rem cmd rereads this file line by line, so pull and restart stay on one line: if git pull moved HEAD,
rem restart the new install.bat once. The restarted run does not pull, so the file cannot change under it.
if not defined FN_INSTALL_RESTARTED ((git pull --ff-only || echo Warning: git pull failed - local changes or no upstream. Continuing with the current code.) & for /f %%H in ('git rev-parse HEAD') do if not "%%H"=="%OLD%" set "FN_INSTALL_RESTARTED=1" & "%~f0" %*)
git submodule sync --recursive
if errorlevel 1 goto fail
git submodule update --init --recursive
if errorlevel 1 goto fail
goto libcheck
:zip
rem ZIP has no .git, so the submodule commit is unknown: fetch the commit written in libs\FingerReader.commit
if not exist "%LIB%.commit" (
    echo libs\FingerReader.commit is missing. Download the full ZIP again.
    goto fail
)
set /p PIN=<"%LIB%.commit"
set "CUR="
if exist "%LIB%\.git" for /f %%H in ('git -C libs/FingerReader rev-parse HEAD') do set "CUR=%%H"
if "%CUR%"=="%PIN%" goto libcheck
if exist "%LIB%" rmdir /s /q "%LIB%"
git init -q libs/FingerReader
git -C libs/FingerReader fetch -q --depth 1 https://github.com/asimov-archive/OSS26_FingerReader_lib %PIN% && git -C libs/FingerReader checkout -q FETCH_HEAD || rmdir /s /q "%LIB%"
:libcheck
if not exist "%LIB%\pyproject.toml" (
    echo FingerReader library is missing in %LIB%. Check your network and Git, then run install.bat again.
    goto fail
)

set "VERCHECK=import sys; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 13))"
set "PY="
if defined PYTHON set "PY="%PYTHON%""
if not defined PYTHON for %%V in (3.13 3.12 3.11 3.10) do if not defined PY py -%%V -c "" >nul 2>nul && set "PY=py -%%V"
if not defined PY set "PY=python"

%PY% -c "%VERCHECK%" >nul 2>nul
if errorlevel 1 (
    echo Python 3.10-3.13 is required. Pygame has no build for Python 3.14+ yet.
    echo Install Python 3.12 from https://www.python.org/downloads/
    echo Or run: set PYTHON=C:\path\to\python.exe and then install.bat
    pause
    exit /b 1
)
echo Using Python: %PY%

if exist ".venv\Scripts\python.exe" .venv\Scripts\python.exe -c "%VERCHECK%" >nul 2>nul || (
    echo .venv uses a Python version outside 3.10-3.13. Recreating it ...
    rmdir /s /q .venv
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
.venv\Scripts\python.exe -m pip install -e "%LIB%"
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

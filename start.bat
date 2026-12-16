@echo off
rem Heritage Style Transfer - double-click to start.
rem First start: installs everything (needs internet, once). Later starts: opens the app directly.
rem Optional: start.bat test ^| eval ^| webcam
setlocal
cd /d "%~dp0"
if not exist "scripts\install.py" (
    echo Please extract the whole zip first ^(right-click - Extract All^), then double-click start.bat in the extracted folder.
    pause
    exit /b 1
)

set "PY="
py -3.12 --version >nul 2>&1 && set "PY=py -3.12"
if not defined PY (
    python --version 2>nul | findstr /b /c:"Python 3.12" >nul && set "PY=python"
)
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
if not defined PY (
    echo Python 3.12 is needed and was not found.
    where winget >nul 2>&1 || goto no_python
    choice /m "Install Python 3.12 now with winget"
    if errorlevel 2 goto no_python
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
)
if not defined PY goto no_python

%PY% scripts\install.py
if errorlevel 1 goto failed
"venv\Scripts\python.exe" scripts\run.py %*
goto end

:no_python
echo Please install Python 3.12 from https://www.python.org/downloads/release/python-3128/
echo (tick "Add python.exe to PATH"), then double-click start.bat again.
goto end

:failed
echo.
echo Setup did not finish. Check the internet connection and double-click start.bat again.

:end
pause

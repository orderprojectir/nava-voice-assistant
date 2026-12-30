@echo off
cd /d "%~dp0"
if not exist Nava.exe goto source
Nava.exe --install-ai
goto done
:source
set "PYTHON=%USERPROFILE%\AppData\Local\Programs\Python\Python310\python.exe"
if exist "%PYTHON%" goto install
set "PYTHON=python"
py -3 -V >nul 2>&1
if errorlevel 1 goto install
py -3 -B download.py
goto done
:install
"%PYTHON%" -B download.py
:done
pause

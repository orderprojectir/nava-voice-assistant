@echo off
cd /d "%~dp0"
set "PYTHON=%USERPROFILE%\AppData\Local\Programs\Python\Python310\python.exe"
if exist "%PYTHON%" goto launch
set "PYTHON=python"
py -3 -V >nul 2>&1
if errorlevel 1 goto launch
py -3 -B app.py
goto done
:launch
"%PYTHON%" -B app.py
:done
if errorlevel 1 pause

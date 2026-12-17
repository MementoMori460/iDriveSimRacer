@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw "%~dp0idrive_configurator.py"
) else (
    python "%~dp0idrive_configurator.py"
    if errorlevel 1 pause
)

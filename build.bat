@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
)

.\.venv\Scripts\pip install -r requirements.txt pyinstaller
.\.venv\Scripts\pyinstaller --noconfirm --onefile --noconsole --noupx --icon=assets\icon.ico --version-file=version_info.txt --name "OLEDBlackout" oled_blackout.py

echo.
echo Build complete: dist\OLEDBlackout.exe
pause

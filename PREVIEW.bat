@echo off
rem Rebuilds the local preview from README.md and opens it in the default browser.
cd /d "%~dp0"
where python >nul 2>nul && (python scripts\build-preview.py) || (py scripts\build-preview.py)
if errorlevel 1 (
  echo.
  echo Preview build failed. Install the helper once with:  pip install markdown
  pause
  exit /b 1
)
start "" "%~dp0preview\index.html"

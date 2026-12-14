@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
if not errorlevel 1 (
  py -3 nova_studio.py
  goto done
)
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1
if errorlevel 1 (
  echo Python 3.10 or newer is required. https://www.python.org/downloads/
  pause
  exit /b 1
)
python nova_studio.py
:done
echo Nova Studio stopped. Check any errors above.
pause

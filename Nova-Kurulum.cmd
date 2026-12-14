@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_nova_windows.ps1"
if errorlevel 1 goto fail
if not defined NOVA_HOME set "NOVA_HOME=%LOCALAPPDATA%\NovaStudio"
"%NOVA_HOME%\venv\Scripts\python.exe" "%~dp0nova_wan_setup.py" "%NOVA_HOME%\ComfyUI"
if errorlevel 1 goto fail
echo Installation complete. Run Nova-Baslat.cmd.
pause
exit /b 0
:fail
echo Installation failed. Review the error above.
pause
exit /b 1

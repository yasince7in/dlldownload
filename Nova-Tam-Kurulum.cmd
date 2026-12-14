@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Nova-Tam-Kurulum.ps1" -InstallOllama
if errorlevel 1 (
 echo Kurulum basarisiz. Yukaridaki hata mesajini kontrol edin.
 pause
 exit /b 1
)
echo Nova Studio baslatildi.
pause

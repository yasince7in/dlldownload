@echo off
setlocal
cd /d "%~dp0"
py -3.12 -c "import sys" >nul 2>nul
if errorlevel 1 (
  where winget >nul 2>nul
  if errorlevel 1 goto fail
  winget install --id Python.Python.3.12 --exact --source winget
  if errorlevel 1 goto fail
  echo Python kuruldu. PATH yenilenmesi icin bu dosyayi yeniden acin.
  pause
  exit /b 0
)
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv ".venv"
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -c "import cv2, faster_whisper" >nul 2>nul
if errorlevel 1 (
  ".venv\Scripts\python.exe" setup_local.py speech face --env ".venv"
  if errorlevel 1 goto fail
)
where ffmpeg >nul 2>nul
if errorlevel 1 (
  where winget >nul 2>nul
  if errorlevel 1 goto fail
  winget install --id Gyan.FFmpeg --exact --source winget
  if errorlevel 1 goto fail
  echo FFmpeg kuruldu. PATH yenilenmesi icin bu dosyayi yeniden acin.
  pause
  exit /b 0
)
where ffprobe >nul 2>nul
if errorlevel 1 goto fail
echo Nova Studio: http://127.0.0.1:8765
echo ComfyUI ve model dosyalari ayrica hazir olmalidir.
".venv\Scripts\python.exe" nova_studio.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Kurulum veya baslatma tamamlanamadi. Yukaridaki hatayi kontrol edin.
pause
exit /b 1

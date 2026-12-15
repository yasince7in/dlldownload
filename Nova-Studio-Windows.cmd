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
if not defined NOVA_COMFY_ROOT set "NOVA_COMFY_ROOT=%~dp0ComfyUI"
if not defined NOVA_COMFY_PYTHON set "NOVA_COMFY_PYTHON=%NOVA_COMFY_ROOT%\.venv\Scripts\python.exe"
".venv\Scripts\python.exe" -c "from nova_local_engine import ready; import sys; sys.exit(0 if ready() else 1)"
if not errorlevel 1 goto engine_ready
if exist "%NOVA_COMFY_ROOT%\main.py" if exist "%NOVA_COMFY_PYTHON%" goto start_engine
if not defined NOVA_COMFY_REVISION (
  echo ComfyUI eksik. Dogrulanmis commit SHA icin NOVA_COMFY_REVISION ayarlayin.
  goto fail
)
where git >nul 2>nul
if errorlevel 1 (
  where winget >nul 2>nul
  if errorlevel 1 goto fail
  winget install --id Git.Git --exact --source winget
  if errorlevel 1 goto fail
  echo Git kuruldu. Bu dosyayi yeniden acin.
  pause
  exit /b 0
)
".venv\Scripts\python.exe" nova_install_comfy.py "%NOVA_COMFY_ROOT%" --revision "%NOVA_COMFY_REVISION%"
if errorlevel 1 goto fail
:start_engine
if not exist "%NOVA_COMFY_PYTHON%" (
  echo ComfyUI Python bulunamadi: "%NOVA_COMFY_PYTHON%"
  echo NOVA_COMFY_PYTHON ayarini kontrol edin.
  goto fail
)
".venv\Scripts\python.exe" nova_local_engine.py "%NOVA_COMFY_ROOT%" "%NOVA_COMFY_PYTHON%"
if errorlevel 1 goto fail
:engine_ready
echo ComfyUI hazir. Model dosyalarini Studio icinden kontrol edin.
".venv\Scripts\python.exe" nova_studio.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Kurulum veya baslatma tamamlanamadi. Yukaridaki hatayi kontrol edin.
pause
exit /b 1

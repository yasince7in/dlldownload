$ErrorActionPreference = "Stop"
$Root = Join-Path $env:LOCALAPPDATA "NovaStudio"
if ($env:NOVA_HOME) { $Root = $env:NOVA_HOME }
$Py = Join-Path $Root "venv\Scripts\python.exe"
$Comfy = Join-Path $Root "ComfyUI"
if (-not (Test-Path $Py)) { throw "Run install_nova_windows.ps1 first." }
$Process = Start-Process -FilePath $Py -ArgumentList @("main.py","--listen","127.0.0.1","--port","8188") -WorkingDirectory $Comfy -PassThru
for ($i=0; $i -lt 120; $i++) {
    if ($Process.HasExited) { throw "ComfyUI exited. Check console output." }
    try {
        $null = Invoke-RestMethod "http://127.0.0.1:8188/system_stats" -TimeoutSec 2
        Start-Process "http://127.0.0.1:8188"
        return
    } catch { Start-Sleep -Seconds 2 }
}
throw "ComfyUI did not become ready within the startup timeout."

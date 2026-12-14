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
        $Studio = Join-Path $PSScriptRoot "nova_studio.py"
        $StudioProcess = Start-Process -FilePath $Py -ArgumentList ('"' + $Studio + '"') -PassThru
        for ($j=0; $j -lt 30; $j++) {
            if ($StudioProcess.HasExited) { throw "Nova Studio exited." }
            try {
                $null = Invoke-WebRequest "http://127.0.0.1:8765/" -UseBasicParsing -TimeoutSec 2
                Start-Process "http://127.0.0.1:8765/"
                return
            } catch { Start-Sleep -Seconds 1 }
        }
        throw "Nova Studio startup timeout."
        return
    } catch { Start-Sleep -Seconds 2 }
}
throw "ComfyUI did not become ready within the startup timeout."

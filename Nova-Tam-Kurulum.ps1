param([string]$DirectorModel="qwen2.5:7b",[string]$ReviewModel="qwen2.5vl:7b",[switch]$InstallOllama)
$ErrorActionPreference="Stop"
function Checked([string]$Exe,[string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed ($LASTEXITCODE)" }
}
$Root=Join-Path $env:LOCALAPPDATA "NovaStudio"
if ($env:NOVA_HOME) {$Root=$env:NOVA_HOME}
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    if (-not $InstallOllama) {throw "Install Ollama first or run with -InstallOllama"}
    Checked "winget" @("install","--id","Ollama.Ollama","--exact","--accept-package-agreements","--accept-source-agreements")
    $env:Path=[Environment]::GetEnvironmentVariable("Path","Machine")+";"+[Environment]::GetEnvironmentVariable("Path","User")
}
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {throw "Restart terminal after Ollama installation"}
& (Join-Path $PSScriptRoot "install_nova_windows.ps1")
$Py=Join-Path $Root "venv\Scripts\python.exe"
Checked $Py @((Join-Path $PSScriptRoot "nova_wan_setup.py"),(Join-Path $Root "ComfyUI"))
try {$null=Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 3}
catch {Start-Process ollama -ArgumentList "serve"}
$ready=$false
for ($i=0;$i -lt 30;$i++) {
    try {$null=Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 2;$ready=$true;break}
    catch {Start-Sleep -Seconds 2}
}
if (-not $ready) {throw "Ollama startup failed"}
foreach ($Model in @($DirectorModel,$ReviewModel) | Select-Object -Unique) {Checked "ollama" @("pull",$Model)}
Checked $Py @((Join-Path $PSScriptRoot "nova_model_center.py"),(Join-Path $Root "ComfyUI"),"--verify")
Write-Host "Core installation complete. Voice profiles and lip sync require separate configuration."
& (Join-Path $PSScriptRoot "start_nova_windows.ps1")

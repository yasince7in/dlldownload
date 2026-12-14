$ErrorActionPreference = "Stop"
$Root = Join-Path $env:LOCALAPPDATA "NovaStudio"
if ($env:NOVA_HOME) { $Root = $env:NOVA_HOME }
function Invoke-Checked {
    param([string]$Exe,[string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed: $LASTEXITCODE" }
}
foreach ($Tool in @("git","python","nvidia-smi","ffmpeg","ffprobe")) {
    if (-not (Get-Command $Tool -ErrorAction SilentlyContinue)) {
        throw "Required tool missing: $Tool. Install it and restart PowerShell."
    }
}
Invoke-Checked "nvidia-smi" @("--query-gpu=name,memory.total,driver_version","--format=csv")
New-Item -ItemType Directory -Force $Root | Out-Null
$Comfy = Join-Path $Root "ComfyUI"
if (-not (Test-Path (Join-Path $Comfy ".git"))) {
    Invoke-Checked "git" @("clone","https://github.com/comfyanonymous/ComfyUI.git",$Comfy)
}
$Venv = Join-Path $Root "venv"
Invoke-Checked "python" @("-m","venv",$Venv)
$Py = Join-Path $Venv "Scripts\python.exe"
Invoke-Checked $Py @("-m","pip","install","--upgrade","pip")
Invoke-Checked $Py @("-m","pip","install","torch","torchvision","torchaudio","--index-url","https://download.pytorch.org/whl/cu128")
Invoke-Checked $Py @("-m","pip","install","-r",(Join-Path $Comfy "requirements.txt"))
Invoke-Checked $Py @("-c","import torch; assert torch.cuda.is_available(); x=torch.ones(16,device='cuda'); print(torch.cuda.get_device_name(0),x.sum().item())")
Write-Host "CUDA test passed. Model weights must still be installed."
Write-Host "Start ComfyUI using start_nova_windows.ps1."

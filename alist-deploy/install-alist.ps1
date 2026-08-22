# ============================================================
#   Alist install/update script for Windows
#   Fetches latest release -> download -> extract -> set admin pwd -> run
#
#   Usage (in a normal PowerShell terminal with internet):
#     powershell -ExecutionPolicy Bypass -File install-alist.ps1
# ============================================================

[CmdletBinding()]
param(
    # Install directory; defaults to this script's folder
    [string]$InstallDir  = (Split-Path -Parent $MyInvocation.MyCommand.Path),
    # Optional: force a specific version, e.g. 3.39.0
    [string]$Version     = "latest",
    # Alist listen port
    [int]$Port           = 5244,
    # Admin username (used on first install)
    [string]$AdminUser   = "admin",
    # Admin password; leave empty to auto-generate a random one
    [string]$AdminPass   = ""
)

$ErrorActionPreference = "Stop"

function Get-LatestVersion {
    $resp = Invoke-RestMethod -Uri "https://api.github.com/repos/AlistGo/alist/releases/latest" -Headers @{ "User-Agent" = "alist-deploy" } -TimeoutSec 30
    return $resp.tag_name
}

function Download-File {
    param([string]$Url, [string]$OutFile)
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($curl) {
        Write-Host ("Downloading via curl.exe: " + $Url) -ForegroundColor Cyan
        & curl.exe -L --fail --retry 3 -o $OutFile $Url
        if ($LASTEXITCODE -ne 0) { throw "curl download failed (exit $LASTEXITCODE)" }
    } else {
        Write-Host ("Downloading via Invoke-WebRequest: " + $Url) -ForegroundColor Cyan
        Invoke-WebRequest -Uri $Url -OutFile $OutFile -UseBasicParsing
    }
}

Write-Host "=======================================" -ForegroundColor Green
Write-Host "  Alist Deploy Script" -ForegroundColor Green
Write-Host "  Install dir: $InstallDir" -ForegroundColor Green
Write-Host "=======================================" -ForegroundColor Green

# 0. Prepare directory
if (-not (Test-Path $InstallDir)) { New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null }
$DataDir = Join-Path $InstallDir "data"
$ExePath = Join-Path $InstallDir "alist.exe"
New-Item -ItemType Directory -Path $DataDir -Force | Out-Null

# 1. Resolve version
if ($Version -eq "latest") {
    $Version = Get-LatestVersion
    Write-Host ("Latest version detected: " + $Version) -ForegroundColor Yellow
} else {
    $Version = "v" + $Version.TrimStart('v')
    Write-Host ("Using specified version: " + $Version) -ForegroundColor Yellow
}

# 2. Download
$ZipPath = Join-Path $InstallDir "alist-windows-amd64.zip"
$DownUrl = "https://github.com/AlistGo/alist/releases/download/$Version/alist-windows-amd64.zip"
Write-Host ("Download URL: " + $DownUrl) -ForegroundColor Cyan

if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
Download-File -Url $DownUrl -OutFile $ZipPath

# 3. Extract
Write-Host "Extracting..." -ForegroundColor Cyan
if (Test-Path $ExePath) { Remove-Item $ExePath -Force -ErrorAction SilentlyContinue }
Expand-Archive -Path $ZipPath -DestinationPath $InstallDir -Force
Remove-Item $ZipPath -Force

if (-not (Test-Path $ExePath)) {
    throw "alist.exe not found after extraction - download may be incomplete"
}

# 4. Init / set admin password (first run only)
Write-Host "Initializing alist data..." -ForegroundColor Cyan
$dataDb = Join-Path $DataDir "data.db"
if (-not (Test-Path $dataDb)) {
    if ($AdminPass) {
        Write-Host ("Setting admin password for user " + $AdminUser + "...") -ForegroundColor Cyan
        & $ExePath admin set $AdminUser $AdminPass --data $DataDir 2>&1 | Out-String | Write-Host
    } else {
        Write-Host "Generating random admin password (note the output below)..." -ForegroundColor Cyan
        & $ExePath admin set $AdminUser --data $DataDir 2>&1 | Out-String | Write-Host
    }
} else {
    Write-Host ("Existing data found ($dataDb) - skipping init.") -ForegroundColor Yellow
}

# 5. Start server
Write-Host ("Starting Alist on port " + $Port + "...") -ForegroundColor Green
Start-Process -FilePath $ExePath -ArgumentList @("server", "--data", $DataDir, "--port", $Port.ToString()) -WorkingDirectory $InstallDir -NoNewWindow:$false

Start-Sleep -Seconds 3
Write-Host ""
Write-Host "=======================================" -ForegroundColor Green
Write-Host "  Alist is running!" -ForegroundColor Green
Write-Host ("  Web:      http://127.0.0.1:" + $Port) -ForegroundColor Cyan
Write-Host ("  Login:    http://127.0.0.1:" + $Port + "/login") -ForegroundColor Cyan
Write-Host ("  Username: " + $AdminUser) -ForegroundColor Yellow
if ($AdminPass) {
    Write-Host ("  Password: " + $AdminPass) -ForegroundColor Yellow
} else {
    Write-Host "  Password: see the random password printed by 'admin set' above" -ForegroundColor Yellow
}
Write-Host "=======================================" -ForegroundColor Green

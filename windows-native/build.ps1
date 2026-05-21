# PowerShell Build & Deploy Script for Sherlock Native (.NET Core WPF)

$ErrorActionPreference = "Stop"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "STARTING SHERLOCK NATIVE COMPILATION" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# 1. Paths Setup
$ProjectDir = $PSScriptRoot
$SourceDataJson = Join-Path $ProjectDir "..\sherlock\sherlock_project\resources\data.json"
$DestDataJson = Join-Path $ProjectDir "data.json"

$ReleaseDest1 = "C:\Users\9tt\.antigravity\sherlock.exe"
$ReleaseDest2 = "C:\Users\9tt\OneDrive\Desktop\sherlock.exe"

# Ensure data.json exists and is copied
if (Test-Path $SourceDataJson) {
    Write-Host "Copying fresh data.json from Python codebase..." -ForegroundColor DarkGreen
    Copy-Item -Path $SourceDataJson -Destination $DestDataJson -Force
} else {
    Write-Host "Warning: Source data.json not found. Using local project version if available." -ForegroundColor Yellow
}

# 2. Restore NuGet dependencies
Write-Host "Restoring dependencies..." -ForegroundColor DarkGreen
dotnet restore $ProjectDir

# 3. Publish single-file executable (win-x64, self-contained)
Write-Host "Building self-contained, single-file executable (win-x64)..." -ForegroundColor DarkGreen
dotnet publish $ProjectDir `
    -c Release `
    -r win-x64 `
    --self-contained true `
    -p:PublishSingleFile=true `
    -p:PublishReadyToRun=true `
    -p:IncludeNativeLibrariesForSelfExtract=true `
    -p:EnableCompressionInSingleFileBundle=true

# 4. Locate the built executable
$PublishDir = Join-Path $ProjectDir "bin\Release\net10.0-windows\win-x64\publish"
$BuiltExe = Join-Path $PublishDir "sherlock-dotnet.exe"

if (-not (Test-Path $BuiltExe)) {
    # Check net8.0 fallback just in case
    $PublishDir = Join-Path $ProjectDir "bin\Release\net8.0-windows\win-x64\publish"
    $BuiltExe = Join-Path $PublishDir "sherlock-dotnet.exe"
}

if (Test-Path $BuiltExe) {
    Write-Host "Successfully compiled executable at: $BuiltExe" -ForegroundColor Green
    
    # 5. Deploy to target directories
    # Ensure directories exist
    $Dir1 = [System.IO.Path]::GetDirectoryName($ReleaseDest1)
    if (-not (Test-Path $Dir1)) {
        New-Item -ItemType Directory -Force -Path $Dir1 | Out-Null
    }
    
    Write-Host "Deploying to: $ReleaseDest1" -ForegroundColor Green
    Copy-Item -Path $BuiltExe -Destination $ReleaseDest1 -Force
    
    Write-Host "Deploying to: $ReleaseDest2" -ForegroundColor Green
    Copy-Item -Path $BuiltExe -Destination $ReleaseDest2 -Force
    
    Write-Host "==================================================" -ForegroundColor Cyan
    Write-Host "BUILD AND DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
    Write-Host "==================================================" -ForegroundColor Cyan
} else {
    Write-Error "Failed to find built executable in publish directory!"
}

$ErrorActionPreference = "Stop"
$repo = "massoniwe/nosql-helper"
$dir = "$env:USERPROFILE\nosql-helper"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Python..."
    winget install -e --id Python.Python.3.13 --accept-source-agreements --accept-package-agreements
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

$tmp = Join-Path $env:TEMP "nosql-helper-dl"
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
New-Item $tmp -ItemType Directory | Out-Null

if (Get-Command gh -ErrorAction SilentlyContinue) {
    $ErrorActionPreference = "Continue"
    gh repo clone $repo "$tmp\src" *>$null
    $ErrorActionPreference = "Stop"
}
if (-not (Test-Path "$tmp\src")) {
    Invoke-WebRequest "https://github.com/$repo/archive/refs/heads/main.zip" -OutFile "$tmp\repo.zip"
    Expand-Archive "$tmp\repo.zip" $tmp
    Rename-Item "$tmp\nosql-helper-main" "src"
}

New-Item $dir -ItemType Directory -Force | Out-Null
Get-ChildItem "$tmp\src" -Force | Where-Object { $_.Name -ne ".git" } | Copy-Item -Destination $dir -Recurse -Force
Remove-Item $tmp -Recurse -Force

& "$dir\install.ps1"

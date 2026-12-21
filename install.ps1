$dir = $PSScriptRoot

python -m pip install -r "$dir\requirements.txt"

if (-not (Test-Path "$dir\secrets.ps1")) {
    $key = $env:LLM_API_KEY
    if (-not $key) { $key = Read-Host "Paste LLM API key" }
    "`$env:LLM_API_KEY = `"$key`"" | Set-Content "$dir\secrets.ps1"
}

$desktop = [Environment]::GetFolderPath("Desktop")
$shell = New-Object -ComObject WScript.Shell
$lnk = $shell.CreateShortcut("$desktop\NoSQL Helper.lnk")
$lnk.TargetPath = "powershell.exe"
$lnk.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$dir\run.ps1`""
$lnk.WorkingDirectory = $dir
$lnk.WindowStyle = 7
$lnk.Save()

Write-Host "Done. Shortcut 'NoSQL Helper' created on the desktop."

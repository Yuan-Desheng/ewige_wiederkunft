# Read-only inventory. No administrator rights, USB changes or card writes.
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Run in Windows PowerShell.' }
$missing = @()
foreach ($tool in 'ssh.exe','ssh-keygen.exe','wsl.exe','usbipd.exe') {
    $found = Get-Command $tool -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { Write-Host "[FOUND] $tool" }
    else { $missing += $tool; Write-Host "[MISSING] $tool" }
}
if ($missing -notcontains 'wsl.exe') {
    Write-Host 'Check for an initialized Ubuntu distribution with VERSION 2. Cancel any installer prompt.'
    & wsl.exe --list --verbose
    if ($LASTEXITCODE -ne 0) { Write-Warning 'WSL not ready.' }
}
if ($missing -notcontains 'usbipd.exe') {
    & usbipd.exe list
    if ($LASTEXITCODE -ne 0) { Write-Warning 'USB service unavailable.' }
}
try {
    Get-Disk | Select-Object -Property @('Number','BusType','Size','IsBoot','IsSystem','IsReadOnly') | Format-Table -AutoSize
} catch { Write-Warning 'Cannot check disks. Do not guess the card.' }
$key = Join-Path $HOME '.ssh\duck'
$secretExists = Test-Path -LiteralPath $key -PathType Leaf
$publicExists = Test-Path -LiteralPath "$key.pub" -PathType Leaf
if ($secretExists -and $publicExists) {
    Write-Host 'Existing duck pair. Do not overwrite. Verify ownership.'
    if ($missing -notcontains 'ssh-keygen.exe') { & ssh-keygen.exe -lf "$key.pub" }
} elseif ($secretExists -or $publicExists) {
    throw 'Incomplete key pair. Stop. Do not overwrite.'
} else { Write-Host 'No duck pair yet.' }
Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'duck_wifi.py') -Algorithm SHA256 | Select-Object -ExpandProperty Hash
Write-Host 'INVENTORY ONLY. Reader compatibility is still unknown.'

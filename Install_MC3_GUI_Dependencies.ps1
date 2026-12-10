# MC3 Music Tools - Windows setup (PowerShell 5.1+)
# Run from any location; the project root is the folder containing this script.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $root
$venvPython = Join-Path $root '.venv\Scripts\python.exe'
$launcher = Join-Path $root 'Launch.bat'

function Fail([string]$message) { throw $message }
function Run-Checked([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { Fail "Command failed (exit $LASTEXITCODE): $exe $($arguments -join ' ')" }
}
function Test-Python312([string]$exe, [string[]]$prefixArgs = @()) {
    # A missing runtime is an expected probe failure, not a setup failure.
    # Windows PowerShell 5.1 can turn native stderr into NativeCommandError
    # under Stop, even with 2>$null. Relax only this probe and check its exit.
    $probePreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & $exe @prefixArgs -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3,12) else 1)' >$null 2>$null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    } finally {
        $ErrorActionPreference = $probePreference
    }
}
function Find-Python312 {
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        if (Test-Python312 $py.Source @('-3.12')) { return @{ exe=$py.Source; args=@('-3.12') } }
    }
    $candidates = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'),
        (Join-Path $env:ProgramFiles 'Python312\python.exe')
    )
    foreach ($p in $candidates) {
        if ((Test-Path -LiteralPath $p -PathType Leaf) -and (Test-Python312 $p)) {
            return @{ exe=$p; args=@() }
        }
    }
    return $null
}

Write-Host '=== MC3 Music Tools - Windows Setup ===' -ForegroundColor Cyan
if (-not (Test-Path -LiteralPath (Join-Path $root 'gui\main.py'))) {
    Fail 'Cannot find gui\main.py. Put this installer in the project root (next to gui and supporting_tools).'
}

$python = Find-Python312
if (-not $python) {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $winget) { Fail 'Python 3.12 not found and winget is unavailable. Install Python 3.12 from python.org, then rerun.' }
    Write-Host 'Installing Python 3.12 with winget...'
    Run-Checked $winget.Source @('install','--id','Python.Python.3.12','--exact','--source','winget','--accept-package-agreements','--accept-source-agreements')
    $python = Find-Python312
    if (-not $python) { Fail 'Python installed but was not detected. Close and reopen PowerShell, then rerun setup.' }
}
Write-Host 'Python 3.12 found.' -ForegroundColor Green

if (-not (Test-Path -LiteralPath $venvPython)) {
    Write-Host 'Creating .venv...'
    Run-Checked $python.exe ($python.args + @('-m','venv',(Join-Path $root '.venv')))
} else {
    Write-Host 'Reusing existing .venv.'
}
if (-not (Test-Python312 $venvPython)) {
    Fail 'The project .venv must use Python 3.12. Rename the existing .venv folder, then rerun setup to create a new one.'
}

Write-Host 'Installing/updating Python dependencies...'
Run-Checked $venvPython @('-m','pip','install','--upgrade','pip')
Run-Checked $venvPython @('-m','pip','install','PySide6>=6.7,<7','numpy>=1.26,<3','scipy>=1.12,<2','soundfile>=0.12,<1','sounddevice>=0.4.6,<1')
Run-Checked $venvPython @('-m','pip','check')

# Pipe Python source to stdin to avoid Windows PowerShell native-argument quote stripping.
$checkCode = @'
import PySide6
import numpy
import scipy
import soundfile
import sounddevice
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
print('All dependencies OK')
'@
$checkCode | & $venvPython -
if ($LASTEXITCODE -ne 0) { Fail 'Python import verification failed.' }

Write-Host 'Checking bundled supporting tools...'
$required = @('supporting_tools\audio_processor.py','supporting_tools\rstm_build.py','supporting_tools\ps_adpcm_encoder.py')
$missing = @()
foreach ($relative in $required) {
    if (Test-Path -LiteralPath (Join-Path $root $relative)) { Write-Host "  OK: $relative" }
    else { $missing += $relative; Write-Warning "Missing: $relative" }
}

# Use the bundled launchers instead of regenerating a console-visible batch file.
$hiddenLauncher = Join-Path $root 'supporting_tools\Launch_No_Shell.ps1'
if (-not (Test-Path -LiteralPath $launcher) -or -not (Test-Path -LiteralPath $hiddenLauncher)) {
    Fail 'Launch.bat or supporting_tools\Launch_No_Shell.ps1 is missing. Restore both from the project distribution.'
}
Write-Host "Launcher ready: $launcher" -ForegroundColor Green
if ($missing.Count -gt 0) {
    Write-Warning 'Setup completed, but some bundled supporting files are missing. Copy them from the complete project distribution before using audio conversion.'
} else {
    Write-Host 'Setup complete. Double-click Launch.bat to start the GUI.' -ForegroundColor Green
}

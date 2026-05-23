param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]] $DoctorArgs
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Doctor = Join-Path $ScriptDir "doctor.py"

function Run-DoctorWith {
  param(
    [string] $Exe,
    [string[]] $PrefixArgs
  )
  Write-Host "Using Python: $Exe $($PrefixArgs -join ' ')"
  $env:PYTHONIOENCODING = "utf-8"
  & $Exe @PrefixArgs $Doctor @DoctorArgs
  exit $LASTEXITCODE
}

function Test-PythonCandidate {
  param(
    [string] $Exe,
    [string[]] $PrefixArgs
  )
  $check = "import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 10) else 1)"
  $oldPreference = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    & $Exe @PrefixArgs -c $check > $null 2> $null
    $code = $LASTEXITCODE
  } catch {
    $code = 1
  } finally {
    $ErrorActionPreference = $oldPreference
  }
  return ($code -eq 0)
}

if ($env:CODEX_PYTHON -and (Test-Path -Path $env:CODEX_PYTHON)) {
  if (Test-PythonCandidate -Exe $env:CODEX_PYTHON -PrefixArgs @()) {
    Run-DoctorWith -Exe $env:CODEX_PYTHON -PrefixArgs @()
  }
  Write-Host "Skipping CODEX_PYTHON because it is not Python 3.10+: $env:CODEX_PYTHON"
}

$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCmd) {
  if (Test-PythonCandidate -Exe $pythonCmd.Source -PrefixArgs @()) {
    Run-DoctorWith -Exe $pythonCmd.Source -PrefixArgs @()
  }
  Write-Host "Skipping python because it is not Python 3.10+: $($pythonCmd.Source)"
}

$pyCmd = Get-Command py -ErrorAction SilentlyContinue
if ($pyCmd) {
  if (Test-PythonCandidate -Exe $pyCmd.Source -PrefixArgs @("-3")) {
    Run-DoctorWith -Exe $pyCmd.Source -PrefixArgs @("-3")
  }
  Write-Host "Skipping py -3 because it did not resolve to Python 3.10+: $($pyCmd.Source)"
}

$runtimeRoot = Join-Path $HOME ".cache\codex-runtimes"
if (Test-Path -Path $runtimeRoot) {
  $bundled = Get-ChildItem -Path $runtimeRoot -Filter "python.exe" -Recurse -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -like "*\dependencies\python\python.exe" } |
    Select-Object -First 1
  if ($bundled) {
    if (Test-PythonCandidate -Exe $bundled.FullName -PrefixArgs @()) {
      Run-DoctorWith -Exe $bundled.FullName -PrefixArgs @()
    }
    Write-Host "Skipping bundled Python because it is not Python 3.10+: $($bundled.FullName)"
  }
}

Write-Error "No Python interpreter was found. Run setup.ps1 to bootstrap Python when winget is available, install Python 3.10+ manually, set CODEX_PYTHON, or run this from a Codex environment with bundled Python."
exit 1

param(
  [string] $CodexHome = "",
  [string] $SkillsRoot = "",
  [string] $DoctorReport = "doctor-report.md",
  [switch] $SkipDoctor,
  [switch] $SkipDeps,
  [switch] $DryRun,
  [switch] $SkipWinget,
  [string] $PythonPackageId = "Python.Python.3.12",
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]] $InstallArgs
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallPy = Join-Path $ScriptDir "install.py"

function Write-Step {
  param([string] $Message)
  Write-Host "[setup] $Message"
}

function New-PythonCandidate {
  param(
    [string] $Label,
    [string] $Exe,
    [string[]] $PrefixArgs = @()
  )
  [pscustomobject]@{
    Label = $Label
    Exe = $Exe
    PrefixArgs = $PrefixArgs
  }
}

function Test-PythonCandidate {
  param(
    [string] $Exe,
    [string[]] $PrefixArgs = @()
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

function Get-PythonVersionText {
  param([object] $Candidate)
  $args = @()
  $args += $Candidate.PrefixArgs
  $args += @("-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])")
  $oldPreference = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    $output = & $Candidate.Exe @args 2> $null
    if ($LASTEXITCODE -eq 0 -and $output) {
      return [string]($output | Select-Object -First 1)
    }
  } catch {
  } finally {
    $ErrorActionPreference = $oldPreference
  }
  return "unknown"
}

function Add-PathCandidate {
  param(
    [System.Collections.Generic.List[object]] $Candidates,
    [string] $Label,
    [string] $Path
  )
  if ($Path -and (Test-Path -LiteralPath $Path)) {
    [void] $Candidates.Add((New-PythonCandidate -Label $Label -Exe $Path))
  }
}

function Find-Python {
  $candidates = New-Object System.Collections.Generic.List[object]

  if ($env:CODEX_PYTHON) {
    Add-PathCandidate -Candidates $candidates -Label "CODEX_PYTHON" -Path $env:CODEX_PYTHON
  }

  $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
  if ($pythonCmd) {
    [void] $candidates.Add((New-PythonCandidate -Label "python on PATH" -Exe $pythonCmd.Source))
  }

  $pyCmd = Get-Command py -ErrorAction SilentlyContinue
  if ($pyCmd) {
    [void] $candidates.Add((New-PythonCandidate -Label "py -3 launcher" -Exe $pyCmd.Source -PrefixArgs @("-3")))
  }

  $runtimeRoot = Join-Path $HOME ".cache\codex-runtimes"
  if (Test-Path -LiteralPath $runtimeRoot) {
    $bundled = Get-ChildItem -LiteralPath $runtimeRoot -Filter "python.exe" -Recurse -ErrorAction SilentlyContinue
    foreach ($item in $bundled) {
      if ($item.FullName -like "*\dependencies\python\python.exe") {
        [void] $candidates.Add((New-PythonCandidate -Label "Codex bundled Python" -Exe $item.FullName))
      }
    }
  }

  $commonRoots = @()
  if ($env:LOCALAPPDATA) {
    $commonRoots += (Join-Path $env:LOCALAPPDATA "Programs\Python")
  }
  if ($env:ProgramFiles) {
    $commonRoots += $env:ProgramFiles
  }
  $programFilesX86 = [Environment]::GetEnvironmentVariable("ProgramFiles(x86)")
  if ($programFilesX86) {
    $commonRoots += $programFilesX86
  }

  foreach ($root in ($commonRoots | Select-Object -Unique)) {
    if (-not (Test-Path -LiteralPath $root)) {
      continue
    }
    $dirs = Get-ChildItem -LiteralPath $root -Directory -Filter "Python*" -ErrorAction SilentlyContinue
    foreach ($dir in $dirs) {
      Add-PathCandidate -Candidates $candidates -Label "common Python install" -Path (Join-Path $dir.FullName "python.exe")
    }
  }

  foreach ($candidate in $candidates) {
    if (Test-PythonCandidate -Exe $candidate.Exe -PrefixArgs $candidate.PrefixArgs) {
      return $candidate
    }
    Write-Step "Skipping unusable Python candidate: $($candidate.Label) -> $($candidate.Exe)"
  }

  return $null
}

function Ensure-Pip {
  param([object] $Candidate)

  $pipArgs = @()
  $pipArgs += $Candidate.PrefixArgs
  $pipArgs += @("-m", "pip", "--version")
  $oldPreference = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    & $Candidate.Exe @pipArgs > $null 2> $null
    $pipCode = $LASTEXITCODE
  } catch {
    $pipCode = 1
  } finally {
    $ErrorActionPreference = $oldPreference
  }

  if ($pipCode -eq 0) {
    return
  }

  Write-Step "pip is not available; trying ensurepip."
  $ensureArgs = @()
  $ensureArgs += $Candidate.PrefixArgs
  $ensureArgs += @("-m", "ensurepip", "--upgrade")
  & $Candidate.Exe @ensureArgs
  if ($LASTEXITCODE -ne 0) {
    throw "pip is not available and ensurepip failed. Install Python with pip support, then rerun setup.ps1."
  }
}

function Install-PythonWithWinget {
  param([string] $PackageId)

  $winget = Get-Command winget -ErrorAction SilentlyContinue
  if (-not $winget) {
    throw "No Python 3.10+ was found, and winget is not available. Install Python 3.10+ manually or run inside Codex Desktop with bundled Python."
  }

  Write-Step "Installing Python through winget package: $PackageId"
  $wingetArgs = @(
    "install",
    "--id", $PackageId,
    "--exact",
    "--source", "winget",
    "--accept-package-agreements",
    "--accept-source-agreements"
  )
  & $winget.Source @wingetArgs
  if ($LASTEXITCODE -ne 0) {
    throw "winget failed with exit code $LASTEXITCODE. Install Python 3.10+ manually, then rerun setup.ps1."
  }
}

if (-not (Test-Path -LiteralPath $InstallPy)) {
  throw "install.py was not found next to setup.ps1: $InstallPy"
}

Write-Step "Searching for Python 3.10+."
$python = Find-Python

if (-not $python) {
  if ($SkipWinget) {
    Write-Error "No Python 3.10+ was found, and -SkipWinget was specified."
    exit 1
  }
  Install-PythonWithWinget -PackageId $PythonPackageId
  Write-Step "Rechecking Python after winget installation."
  $python = Find-Python
}

if (-not $python) {
  Write-Error "No usable Python 3.10+ was found after installation attempt."
  exit 1
}

$version = Get-PythonVersionText -Candidate $python
Write-Step "Using Python: $($python.Label) -> $($python.Exe) $($python.PrefixArgs -join ' ') ($version)"

$env:PYTHONIOENCODING = "utf-8"

if (-not $SkipDeps -and -not $DryRun) {
  Ensure-Pip -Candidate $python
}

$commandArgs = @()
$commandArgs += $python.PrefixArgs
$commandArgs += $InstallPy

if ($CodexHome) {
  $commandArgs += @("--codex-home", $CodexHome)
}
if ($SkillsRoot) {
  $commandArgs += @("--skills-root", $SkillsRoot)
}
if (-not $SkipDeps) {
  $commandArgs += "--install-deps"
}
if ($SkipDoctor) {
  $commandArgs += "--skip-doctor"
}
if ($DoctorReport) {
  $commandArgs += @("--doctor-report", $DoctorReport)
}
if ($DryRun) {
  $commandArgs += "--dry-run"
}
if ($InstallArgs) {
  $commandArgs += $InstallArgs
}

Write-Step "Running install.py."
& $python.Exe @commandArgs
$installCode = $LASTEXITCODE
if ($installCode -ne 0) {
  Write-Error "install.py failed with exit code $installCode."
  exit $installCode
}

Write-Step "Setup completed."

param(
  [ValidateSet("lite","bert")]
  [string]$Mode = "lite"
)
$ErrorActionPreference = "Stop"

# Ensure Python 3.11 via py launcher
if (Get-Command py -ErrorAction SilentlyContinue) {
  & py -3.11 -m venv .venv
} else {
  Write-Host "Python 3.11 not found via 'py' launcher." -ForegroundColor Yellow
  Write-Host "Install Python 3.11 from https://www.python.org/downloads/ then re-run." -ForegroundColor Yellow
  exit 1
}

& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

if ($Mode -eq "bert") {
  if (Test-Path requirements-bert.txt) {
    pip install -r requirements-bert.txt
  } else {
    Write-Error "requirements-bert.txt not found."
  }
}

python -V
pip freeze | Select-Object -First 20
Write-Host "Done. Activate venv next time with: .\.venv\Scripts\Activate.ps1" -ForegroundColor Green

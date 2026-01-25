$ErrorActionPreference = "Stop"

if (!(Test-Path ".venv")) {
  Write-Host "Creating venv at .venv ..."
  python -m venv .venv
}

.\.venv\Scripts\activate
pip install -r backend\requirements.txt
python backend\scripts\build_artifacts.py


# CPO Agent Setup (PowerShell)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CPO Agent Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    python --version | Out-Null
    Write-Host "[OK] Python found" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python not found. Please install Python 3.10+" -ForegroundColor Red
    Write-Host "Download: https://www.python.org/downloads/"
    Read-Host "Press Enter to exit"
    exit 1
}

# Install deps
Write-Host "`nInstalling dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Dependency install failed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "[OK] Dependencies installed" -ForegroundColor Green

# Check API key
$key = [Environment]::GetEnvironmentVariable("DEEPSEEK_KEY", "User")
if (-not $key) {
    $key = [Environment]::GetEnvironmentVariable("DEEPSEEK_API_KEY", "User")
}
if ($key) {
    Write-Host "[OK] DEEPSEEK_KEY configured" -ForegroundColor Green
} else {
    Write-Host "[WARN] DEEPSEEK_KEY not set" -ForegroundColor Yellow
    Write-Host "  Run: `$env:DEEPSEEK_KEY='sk-your-key-here'"
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  To start: .\run.bat  or  streamlit run cpo_dashboard.py" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Read-Host "Press Enter to exit"

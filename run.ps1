# Start CPO Agent Dashboard (PowerShell)
Write-Host "Starting CPO Agent Dashboard..." -ForegroundColor Cyan
Write-Host "Open http://localhost:8501 in your browser" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
streamlit run cpo_dashboard.py

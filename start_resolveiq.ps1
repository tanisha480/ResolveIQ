
$project = "C:\Users\User\ResolveIQ"

# Start FastAPI backend in a new PowerShell window
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$project\backend'; .\.venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
)

# Start React frontend in a new PowerShell window
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "Set-Location '$project\frontend'; npm run dev"
)

Write-Host "ResolveIQ backend and frontend are starting..." -ForegroundColor Green
Write-Host "Backend: http://127.0.0.1:8001/docs"
Write-Host "Frontend: http://localhost:5173/"

# LumenTOR Startup Script for PowerShell
# Sets API keys and starts the application

Write-Host "Setting up LumenTOR..." -ForegroundColor Cyan
$env:GOOGLE_VISION_API_KEY = "AIzaSyArcX7nGzv-fDDxt7G4kRPKGAqkVwtBsQE"
$env:GEMINI_API_KEY = "AIzaSyBzIlPxN3XzYaOpa398nWlRjufdZxjJThM"

Write-Host "API keys configured" -ForegroundColor Green
Write-Host ""
Write-Host "Starting LumenTOR..." -ForegroundColor Cyan
Write-Host "Dashboard will be available at: http://localhost:5000/dashboard" -ForegroundColor Yellow
Write-Host ""

python app.py

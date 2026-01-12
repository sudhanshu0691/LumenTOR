@echo off
REM LumenTOR Startup Script for Windows
REM Sets API keys and starts the application

echo Setting up LumenTOR...
set GOOGLE_VISION_API_KEY=AIzaSyArcX7nGzv-fDDxt7G4kRPKGAqkVwtBsQE
set GEMINI_API_KEY=AIzaSyBzIlPxN3XzYaOpa398nWlRjufdZxjJThM

echo API keys configured
echo.
echo Starting LumenTOR...
echo Dashboard will be available at: http://localhost:5000/dashboard
echo.

python app.py

pause

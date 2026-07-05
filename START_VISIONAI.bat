@echo off
title VisionAI - Starting...
color 0A
echo.
echo  ====================================
echo    VisionAI - Starting Backend...
echo  ====================================
echo.

cd /d "C:\Users\nivet\OneDrive\Documents\VisionAI"

echo  Starting Flask server...
start "" http://127.0.0.1:8000

timeout /t 3 /nobreak > nul

py app.py

pause
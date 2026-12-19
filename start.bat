@echo off
title MedAtlas-3D Server
cd /d "C:\Users\ADMIN\Downloads\MedAtlas-3D"
start http://127.0.0.1:8000
python -m uvicorn app:app --port 8000
pause

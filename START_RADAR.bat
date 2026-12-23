@echo off
cd /d "%~dp0"
python gpu_radar.py --live --limit 15
pause

@echo off
echo Starting M365 Update Monitor Scheduler...
echo This will run main.py every 3 hours
echo Press Ctrl+C to stop the scheduler
echo.

cd /d "%~dp0"
python scheduler.py

pause
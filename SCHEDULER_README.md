# M365 Update Monitor Scheduler

This document explains how to set up automatic execution of main.py every 3 hours.

## Option 1: Python Scheduler (Recommended for Development)

1. Install the required dependency:
   ```bash
   pip install schedule
   ```

2. Run the scheduler:
   ```bash
   python scheduler.py
   ```
   
   Or double-click `start_scheduler.bat`

3. The scheduler will:
   - Run main.py immediately
   - Then run it every 3 hours
   - Log all activities
   - Keep running until you stop it (Ctrl+C)

## Option 2: Windows Task Scheduler (Recommended for Production)

1. Open PowerShell as Administrator
2. Navigate to the project directory
3. Run the setup script:
   ```powershell
   .\setup_task_scheduler.ps1
   ```

4. The task will:
   - Run main.py every 3 hours automatically
   - Start immediately and continue even after reboot
   - Run in the background

### Managing the Windows Task

- View task: `Get-ScheduledTask -TaskName "M365UpdateMonitor"`
- Remove task: `Unregister-ScheduledTask -TaskName "M365UpdateMonitor"`
- Or use the Windows Task Scheduler GUI

## Files Created

- `scheduler.py` - Python-based scheduler
- `start_scheduler.bat` - Easy way to start Python scheduler
- `setup_task_scheduler.ps1` - Sets up Windows Task Scheduler
- `SCHEDULER_README.md` - This documentation

## Notes

- Both methods will run main.py every 3 hours
- The Python scheduler needs to stay running
- Windows Task Scheduler runs in the background automatically
- Check logs for execution status and any errors
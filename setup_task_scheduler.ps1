# PowerShell script to set up Windows Task Scheduler for M365 Update Monitor
# Run this as Administrator

$TaskName = "M365UpdateMonitor"
$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
$MainPyPath = Join-Path $ScriptPath "main.py"
$PythonExe = "python"

# Check if task already exists
$ExistingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

if ($ExistingTask) {
    Write-Host "Task '$TaskName' already exists. Removing it first..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create the action
$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument $MainPyPath -WorkingDirectory $ScriptPath

# Create the trigger (every 3 hours)
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 3) -RepetitionDuration ([TimeSpan]::MaxValue)

# Create the principal (run as current user)
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive

# Create the settings
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register the task
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Runs M365 Update Monitor every 3 hours"

Write-Host "Task '$TaskName' has been created successfully!" -ForegroundColor Green
Write-Host "The task will run every 3 hours starting now." -ForegroundColor Green
Write-Host "You can manage it in Task Scheduler or run: Get-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Cyan
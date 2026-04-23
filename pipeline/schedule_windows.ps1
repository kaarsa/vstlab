# Run this once as Administrator to register all scheduled tasks
# Usage: powershell -ExecutionPolicy Bypass -File schedule_windows.ps1

$python = "python"
$pipelineDir = "D:\prokkis\pipeline"

# Job 1 — Keyword Harvester — every Sunday at 02:00
$action1 = New-ScheduledTaskAction -Execute $python -Argument "run_all.py job1" -WorkingDirectory $pipelineDir
$trigger1 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "02:00"
Register-ScheduledTask -TaskName "VST_Job1_KeywordHarvester" -Action $action1 -Trigger $trigger1 -RunLevel Highest -Force

# Job 2+3+Deals — Nightly content gen + deploy — every day at 03:00
$action2 = New-ScheduledTaskAction -Execute $python -Argument "run_all.py nightly" -WorkingDirectory $pipelineDir
$trigger2 = New-ScheduledTaskTrigger -Daily -At "03:00"
Register-ScheduledTask -TaskName "VST_Job2_NightlyContent" -Action $action2 -Trigger $trigger2 -RunLevel Highest -Force

# Job 4 — Link Checker — every Monday at 06:00
$action4 = New-ScheduledTaskAction -Execute $python -Argument "run_all.py job4" -WorkingDirectory $pipelineDir
$trigger4 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At "06:00"
Register-ScheduledTask -TaskName "VST_Job4_LinkChecker" -Action $action4 -Trigger $trigger4 -RunLevel Highest -Force

# Job 5 — Revenue Dashboard — every day at 23:00
$action5 = New-ScheduledTaskAction -Execute $python -Argument "run_all.py job5" -WorkingDirectory $pipelineDir
$trigger5 = New-ScheduledTaskTrigger -Daily -At "23:00"
Register-ScheduledTask -TaskName "VST_Job5_Dashboard" -Action $action5 -Trigger $trigger5 -RunLevel Highest -Force

# Job 6 — Content Refresh — 1st of each month at 05:00
$action6 = New-ScheduledTaskAction -Execute $python -Argument "run_all.py job6" -WorkingDirectory $pipelineDir
$trigger6 = New-ScheduledTaskTrigger -Monthly -DaysOfMonth 1 -At "05:00"
Register-ScheduledTask -TaskName "VST_Job6_ContentRefresh" -Action $action6 -Trigger $trigger6 -RunLevel Highest -Force

Write-Host "All 5 scheduled tasks registered. Check Task Scheduler to confirm."

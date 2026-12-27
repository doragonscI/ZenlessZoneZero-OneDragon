<#
注册/卸载个人定时任务到 Windows 计划任务（需要管理员权限，运行级别为最高）。

用法（项目根目录）：
    powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1 -DryRun
    powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1
    powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1 -Uninstall

每个启用的任务注册为「ZZZ-OneDragon-<任务名>」，按 schedule.yml 的 time / weekdays 每周触发，
执行 run_scheduled.py --job <任务名>；错过时间后开机由 StartWhenAvailable 补跑。
#>
param(
    [string]$ConfigPath = (Join-Path $PSScriptRoot 'schedule.yml'),
    [string]$TaskPrefix = 'ZZZ-OneDragon-',
    [string]$PythonExe = '',
    [switch]$DryRun,
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $PythonExe) {
    $candidate = Join-Path $root '.venv\Scripts\python.exe'
    $PythonExe = if (Test-Path $candidate) { $candidate } else { 'python' }
}
$runner = Join-Path $PSScriptRoot 'run_scheduled.py'
$dayNames = @{ 1 = 'Monday'; 2 = 'Tuesday'; 3 = 'Wednesday'; 4 = 'Thursday'; 5 = 'Friday'; 6 = 'Saturday'; 7 = 'Sunday' }

if (-not $DryRun) {
    $isAdmin = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $isAdmin) {
        throw '注册 Windows 计划任务需要管理员权限，请用管理员 PowerShell 运行本脚本。'
    }
}

if ($Uninstall) {
    $tasks = Get-ScheduledTask -TaskName "$TaskPrefix*" -ErrorAction SilentlyContinue
    if (-not $tasks) { Write-Host '没有找到已注册的个人定时任务'; return }
    foreach ($task in $tasks) {
        if ($DryRun) {
            Write-Host "[DryRun] 注销计划任务 $($task.TaskName)"
        } else {
            Unregister-ScheduledTask -TaskName $task.TaskName -Confirm:$false
            Write-Host "已注销 $($task.TaskName)"
        }
    }
    return
}

if (-not (Test-Path $ConfigPath)) {
    throw "任务清单不存在: $ConfigPath（请先复制 schedule.example.yml 为 schedule.yml）"
}

$parseCode = @'
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import schedule_core as s
jobs = s.load_schedule(Path(sys.argv[2]))
print(json.dumps([{
    'name': j.name, 'time': j.time, 'apps': list(j.apps), 'instance_idx': j.instance_idx,
    'group_id': j.group_id, 'weekdays': list(j.weekdays), 'close_game': j.close_game, 'enabled': j.enabled,
} for j in jobs], ensure_ascii=False))
'@
$jsonText = & $PythonExe -c $parseCode $PSScriptRoot $ConfigPath
if ($LASTEXITCODE -ne 0) { throw '解析任务清单失败' }
$jobs = $jsonText | ConvertFrom-Json

foreach ($job in $jobs) {
    if (-not $job.enabled) {
        Write-Host "跳过已停用任务: $($job.name)"
        continue
    }
    $taskName = "$TaskPrefix$($job.name)"
    $days = @($job.weekdays | ForEach-Object { $dayNames[[int]$_] })
    Write-Host "任务 $taskName : $($job.apps -join ' -> ') @ $($job.time) ($($days -join ','))"
    if ($DryRun) {
        Write-Host "  [DryRun] 动作: $PythonExe `"$runner`" --job `"$($job.name)`" (工作目录 $root)"
        continue
    }
    $at = [datetime]::ParseExact($job.time, 'HH:mm', [System.Globalization.CultureInfo]::InvariantCulture)
    $action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$runner`" --job `"$($job.name)`"" -WorkingDirectory $root
    $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $days -At $at
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 3)
    $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal `
        -Description "绝区零一条龙个人定时任务: $($job.name)" -Force | Out-Null
    Write-Host '  已注册'
}

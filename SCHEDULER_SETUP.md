# Scheduled Watcher - Setup Instructions

**Script:** scheduled_watcher.py
**Frequency:** Every 5 minutes
**Purpose:** Monitor Inbox, classify files, update dashboard

---

## Windows Task Scheduler Setup

### Method 1: Using PowerShell (Recommended)

Run this PowerShell command as Administrator:

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "C:\FTE_Agent\scheduled_watcher.py" -WorkingDirectory "C:\FTE_Agent"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::MaxValue)
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName "AI_Employee_Watcher" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "AI Employee vault watcher - runs every 5 minutes"
```

### Method 2: Using Task Scheduler GUI

1. Open Task Scheduler (taskschd.msc)
2. Click "Create Basic Task"
3. Name: `AI_Employee_Watcher`
4. Trigger: Daily
5. Start: Today at current time
6. Action: Start a program
   - Program: `python`
   - Arguments: `C:\FTE_Agent\scheduled_watcher.py`
   - Start in: `C:\FTE_Agent`
7. After creation, edit the task:
   - Triggers tab → Edit → Advanced settings
   - Check "Repeat task every: 5 minutes"
   - Duration: Indefinitely
8. Click OK

### Method 3: Using schtasks Command

```cmd
schtasks /create /tn "AI_Employee_Watcher" /tr "python C:\FTE_Agent\scheduled_watcher.py" /sc minute /mo 5 /st 00:00 /du 9999:59 /f
```

---

## Linux/Mac Cron Setup

### Add to Crontab

1. Open crontab editor:
```bash
crontab -e
```

2. Add this line:
```bash
*/5 * * * * cd /path/to/FTE_Agent && python scheduled_watcher.py >> watcher_cron.log 2>&1
```

Replace `/path/to/FTE_Agent` with your actual path.

### Cron Format Explanation
```
*/5 * * * *
│   │ │ │ │
│   │ │ │ └─── Day of week (0-7, Sunday=0 or 7)
│   │ │ └───── Month (1-12)
│   │ └─────── Day of month (1-31)
│   └───────── Hour (0-23)
└─────────────── Minute (0-59) - */5 means every 5 minutes
```

### Verify Cron Job

```bash
# List cron jobs
crontab -l

# Check cron service status
sudo systemctl status cron
```

---

## Verification

### Test the Script Manually

```bash
cd C:\FTE_Agent
python scheduled_watcher.py
```

Expected output:
```
[2026-03-31 16:52:05] ============================================================
[2026-03-31 16:52:05] Scheduled Watcher - Starting
[2026-03-31 16:52:05] Inbox empty - no action needed
[2026-03-31 16:52:05] Vault Stats: Inbox=0, Needs_Action=4, Done=2
[2026-03-31 16:52:05] Run complete: 0 files processed
[2026-03-31 16:52:05] ============================================================
```

### Check Log File

```bash
# View watcher log
cat watcher_log.txt

# Monitor in real-time (Linux/Mac)
tail -f watcher_log.txt

# Monitor in real-time (Windows PowerShell)
Get-Content watcher_log.txt -Wait
```

### Windows: Verify Task is Running

```powershell
# Check task status
Get-ScheduledTask -TaskName "AI_Employee_Watcher"

# View task history
Get-ScheduledTask -TaskName "AI_Employee_Watcher" | Get-ScheduledTaskInfo

# Run task manually
Start-ScheduledTask -TaskName "AI_Employee_Watcher"
```

### Linux: Verify Cron Job

```bash
# Check cron logs
grep CRON /var/log/syslog | tail -20

# Or on some systems
journalctl -u cron | tail -20
```

---

## Troubleshooting

### Windows Task Scheduler Issues

**Task doesn't run:**
- Check Python is in PATH: `python --version`
- Use full Python path: `C:\Users\YourUser\AppData\Local\Programs\Python\Python314\python.exe`
- Check "Run whether user is logged on or not"
- Ensure "Start in" directory is set to `C:\FTE_Agent`

**Permission errors:**
- Run Task Scheduler as Administrator
- Check file permissions on C:\FTE_Agent

**Task runs but no output:**
- Check watcher_log.txt for errors
- Run script manually to test
- Check Windows Event Viewer for errors

### Linux Cron Issues

**Cron job not running:**
```bash
# Check cron service
sudo systemctl status cron

# Start cron if stopped
sudo systemctl start cron

# Check cron logs
grep CRON /var/log/syslog
```

**Python not found:**
- Use full Python path in crontab
- Find path: `which python` or `which python3`
- Update crontab: `*/5 * * * * cd /path && /usr/bin/python3 scheduled_watcher.py`

**Environment issues:**
- Add PATH to crontab:
```bash
PATH=/usr/local/bin:/usr/bin:/bin
*/5 * * * * cd /path && python scheduled_watcher.py
```

---

## Management Commands

### Windows

```powershell
# Stop the task
Stop-ScheduledTask -TaskName "AI_Employee_Watcher"

# Start the task
Start-ScheduledTask -TaskName "AI_Employee_Watcher"

# Disable the task
Disable-ScheduledTask -TaskName "AI_Employee_Watcher"

# Enable the task
Enable-ScheduledTask -TaskName "AI_Employee_Watcher"

# Delete the task
Unregister-ScheduledTask -TaskName "AI_Employee_Watcher" -Confirm:$false
```

### Linux

```bash
# Edit crontab
crontab -e

# Remove all cron jobs
crontab -r

# List cron jobs
crontab -l

# Disable specific job (comment it out)
crontab -e
# Add # at start of line: # */5 * * * * ...
```

---

## What the Watcher Does

Every 5 minutes:
1. Checks Inbox for new files
2. Classifies any new files (Needs_Action or Done)
3. Moves files to appropriate folders
4. Updates Dashboard with current stats
5. Logs all activity to watcher_log.txt

---

## Log Rotation (Optional)

### Windows PowerShell Script

Create `rotate_logs.ps1`:
```powershell
$logFile = "C:\FTE_Agent\watcher_log.txt"
$maxSize = 10MB

if ((Get-Item $logFile).Length -gt $maxSize) {
    $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    Move-Item $logFile "C:\FTE_Agent\watcher_log_$timestamp.txt"
    New-Item $logFile -ItemType File
}
```

Schedule to run daily.

### Linux Logrotate

Create `/etc/logrotate.d/ai-employee`:
```
/path/to/FTE_Agent/watcher_log.txt {
    daily
    rotate 7
    compress
    missingok
    notifempty
}
```

---

## Performance

- **Execution Time:** < 2 seconds per run
- **CPU Usage:** Minimal
- **Memory Usage:** < 50MB
- **Disk I/O:** Minimal (only when files present)
- **Log Growth:** ~100 bytes per run (~30KB per day)

---

## Security

- Script runs with user permissions (not admin)
- No network access required
- Only accesses local vault files
- All actions logged
- No sensitive data in logs

---

## Next Steps

1. Choose your platform (Windows or Linux)
2. Run the setup command
3. Verify task is scheduled
4. Test manually: `python scheduled_watcher.py`
5. Wait 5 minutes and check watcher_log.txt
6. Add test files to Inbox to verify classification

---

**Status:** Ready to schedule
**Frequency:** Every 5 minutes
**Error Handling:** Built-in with logging
**Platform:** Windows & Linux compatible

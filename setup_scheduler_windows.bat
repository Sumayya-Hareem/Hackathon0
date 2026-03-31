@echo off
REM AI Employee - Windows Task Scheduler Setup
REM Run this script as Administrator

echo ============================================================
echo AI EMPLOYEE - WINDOWS SCHEDULER SETUP
echo ============================================================
echo.

REM Get current directory
set SCRIPT_DIR=%~dp0
set SCRIPT_PATH=%SCRIPT_DIR%scheduled_watcher.py

echo Script location: %SCRIPT_PATH%
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found in PATH
    echo Please install Python or add it to PATH
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Create the scheduled task
echo Creating scheduled task...
schtasks /create /tn "AI_Employee_Watcher" /tr "python \"%SCRIPT_PATH%\"" /sc minute /mo 5 /st 00:00 /du 9999:59 /f

if errorlevel 1 (
    echo [ERROR] Failed to create scheduled task
    echo Please run this script as Administrator
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Scheduled task created!
echo.
echo Task Name: AI_Employee_Watcher
echo Frequency: Every 5 minutes
echo Script: %SCRIPT_PATH%
echo.
echo ============================================================
echo VERIFICATION
echo ============================================================
echo.

REM Test the script
echo Testing script execution...
python "%SCRIPT_PATH%"

if errorlevel 1 (
    echo [WARNING] Script test failed
    echo Check the error above
) else (
    echo [OK] Script test successful
)

echo.
echo ============================================================
echo MANAGEMENT COMMANDS
echo ============================================================
echo.
echo View task status:
echo   schtasks /query /tn "AI_Employee_Watcher"
echo.
echo Run task manually:
echo   schtasks /run /tn "AI_Employee_Watcher"
echo.
echo Delete task:
echo   schtasks /delete /tn "AI_Employee_Watcher" /f
echo.
echo View logs:
echo   type watcher_log.txt
echo.
echo ============================================================
echo SETUP COMPLETE
echo ============================================================
echo.
echo The watcher will run every 5 minutes automatically.
echo Check watcher_log.txt for activity logs.
echo.

pause

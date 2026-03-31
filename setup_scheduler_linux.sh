#!/bin/bash
# AI Employee - Linux/Mac Cron Setup

echo "============================================================"
echo "AI EMPLOYEE - LINUX/MAC CRON SETUP"
echo "============================================================"
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
SCRIPT_PATH="$SCRIPT_DIR/scheduled_watcher.py"

echo "Script location: $SCRIPT_PATH"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "[ERROR] Python not found"
    echo "Please install Python first"
    exit 1
fi

# Determine Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

echo "[OK] Python found: $PYTHON_CMD"
echo ""

# Test the script
echo "Testing script execution..."
cd "$SCRIPT_DIR"
$PYTHON_CMD "$SCRIPT_PATH"

if [ $? -ne 0 ]; then
    echo "[WARNING] Script test failed"
    echo "Check the error above"
else
    echo "[OK] Script test successful"
fi

echo ""
echo "============================================================"
echo "CRON SETUP"
echo "============================================================"
echo ""

# Create cron job entry
CRON_JOB="*/5 * * * * cd $SCRIPT_DIR && $PYTHON_CMD scheduled_watcher.py >> watcher_cron.log 2>&1"

echo "Cron job to add:"
echo "$CRON_JOB"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "scheduled_watcher.py"; then
    echo "[INFO] Cron job already exists"
    echo ""
    read -p "Replace existing cron job? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled"
        exit 0
    fi
    # Remove old entry
    crontab -l 2>/dev/null | grep -v "scheduled_watcher.py" | crontab -
fi

# Add cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

if [ $? -eq 0 ]; then
    echo "[SUCCESS] Cron job added!"
else
    echo "[ERROR] Failed to add cron job"
    exit 1
fi

echo ""
echo "============================================================"
echo "VERIFICATION"
echo "============================================================"
echo ""

echo "Current crontab:"
crontab -l | grep "scheduled_watcher.py"

echo ""
echo "============================================================"
echo "MANAGEMENT COMMANDS"
echo "============================================================"
echo ""
echo "View cron jobs:"
echo "  crontab -l"
echo ""
echo "Edit cron jobs:"
echo "  crontab -e"
echo ""
echo "Remove all cron jobs:"
echo "  crontab -r"
echo ""
echo "View logs:"
echo "  cat $SCRIPT_DIR/watcher_cron.log"
echo ""
echo "Monitor logs in real-time:"
echo "  tail -f $SCRIPT_DIR/watcher_cron.log"
echo ""
echo "============================================================"
echo "SETUP COMPLETE"
echo "============================================================"
echo ""
echo "The watcher will run every 5 minutes automatically."
echo "Check watcher_cron.log for activity logs."
echo ""

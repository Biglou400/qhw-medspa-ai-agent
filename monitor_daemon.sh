#!/bin/bash
# QHW MEDSPA AI Agent - Monitoring Daemon
# This script continuously monitors the server and restarts it if needed

LOG_FILE="/home/ubuntu/qhw_medspa_ai_agent/logs/monitor.log"
HEALTH_URL="https://8000-ir6e92g84o1yrblaapjby-45032d84.manusvm.computer/health"
CHECK_INTERVAL=300  # Check every 5 minutes (300 seconds)

echo "========================================" >> "$LOG_FILE"
echo "Monitor Daemon Started: $(date)" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

while true; do
    # Check if server is responding
    if curl -f -s "$HEALTH_URL" > /dev/null 2>&1; then
        echo "[$(date)] ✅ Server is healthy" >> "$LOG_FILE"
    else
        echo "[$(date)] ❌ Server is down! Attempting restart..." >> "$LOG_FILE"
        
        # Attempt to restart
        cd /home/ubuntu/qhw_medspa_ai_agent
        ./start_production.sh >> "$LOG_FILE" 2>&1
        
        # Wait a bit and check again
        sleep 10
        if curl -f -s "$HEALTH_URL" > /dev/null 2>&1; then
            echo "[$(date)] ✅ Server restarted successfully" >> "$LOG_FILE"
        else
            echo "[$(date)] ❌ Server restart failed" >> "$LOG_FILE"
        fi
    fi
    
    # Wait before next check
    sleep $CHECK_INTERVAL
done


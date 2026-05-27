#!/bin/bash
# QHW MEDSPA AI Agent - Production Stop Script

set -e

# Configuration
PID_FILE="/home/ubuntu/qhw_medspa_ai_agent/gunicorn.pid"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}QHW MEDSPA AI Agent - Production Stop${NC}"
echo -e "${YELLOW}========================================${NC}"

# Check if PID file exists
if [ ! -f "$PID_FILE" ]; then
    echo -e "${YELLOW}No PID file found. Server may not be running.${NC}"
    
    # Try to find and kill any running gunicorn processes
    PIDS=$(pgrep -f "gunicorn.*qhw_medspa")
    if [ -n "$PIDS" ]; then
        echo -e "${YELLOW}Found running processes: $PIDS${NC}"
        echo -e "${YELLOW}Killing processes...${NC}"
        kill $PIDS
        sleep 2
        echo -e "${GREEN}✅ Processes stopped${NC}"
    else
        echo -e "${GREEN}No running processes found${NC}"
    fi
    exit 0
fi

# Read PID
PID=$(cat "$PID_FILE")

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${YELLOW}Stopping server (PID: $PID)...${NC}"
    
    # Send TERM signal
    kill -TERM $PID
    
    # Wait for graceful shutdown
    for i in {1..10}; do
        if ! ps -p $PID > /dev/null 2>&1; then
            echo -e "${GREEN}✅ Server stopped gracefully${NC}"
            rm -f "$PID_FILE"
            exit 0
        fi
        sleep 1
    done
    
    # Force kill if still running
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}Forcing shutdown...${NC}"
        kill -9 $PID
        sleep 1
        echo -e "${GREEN}✅ Server stopped (forced)${NC}"
    fi
else
    echo -e "${YELLOW}Process not running, removing stale PID file${NC}"
fi

# Remove PID file
rm -f "$PID_FILE"

echo -e "${GREEN}========================================${NC}"


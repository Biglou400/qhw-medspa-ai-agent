#!/bin/bash
# QHW MEDSPA AI Agent - Production Startup Script

set -e

# Configuration
APP_DIR="/home/ubuntu/qhw_medspa_ai_agent"
VENV_DIR="/home/ubuntu/qhw_medspa_ai_agent/venv"
LOG_DIR="/home/ubuntu/qhw_medspa_ai_agent/logs"
PID_FILE="/home/ubuntu/qhw_medspa_ai_agent/gunicorn.pid"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}QHW MEDSPA AI Agent - Production Start${NC}"
echo -e "${GREEN}========================================${NC}"

# Change to app directory
cd "$APP_DIR"

# Set Python path
export PYTHONPATH="$APP_DIR:$PYTHONPATH"

# Check if already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}Server is already running (PID: $PID)${NC}"
        echo -e "${YELLOW}Use ./stop_production.sh to stop it first${NC}"
        exit 1
    else
        echo -e "${YELLOW}Removing stale PID file${NC}"
        rm -f "$PID_FILE"
    fi
fi

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Start Gunicorn
echo -e "${GREEN}Starting Gunicorn server...${NC}"
gunicorn \
    --config gunicorn_config.py \
    --pythonpath "$APP_DIR" \
    "src.main:app" \
    >> "$LOG_DIR/startup.log" 2>&1 &

# Wait a moment for server to start
sleep 3

# Check if server started successfully
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Server started successfully!${NC}"
        echo -e "${GREEN}PID: $PID${NC}"
        echo -e "${GREEN}Listening on: http://0.0.0.0:5000${NC}"
        echo -e "${GREEN}Logs: $LOG_DIR${NC}"
        
        # Test health endpoint
        sleep 2
        if curl -s http://localhost:5000/health > /dev/null 2>&1; then
            echo -e "${GREEN}✅ Health check passed${NC}"
        else
            echo -e "${YELLOW}⚠️  Server started but health check failed${NC}"
        fi
    else
        echo -e "${RED}❌ Server failed to start${NC}"
        echo -e "${RED}Check logs at: $LOG_DIR/error.log${NC}"
        exit 1
    fi
else
    echo -e "${RED}❌ PID file not created${NC}"
    echo -e "${RED}Check logs at: $LOG_DIR/error.log${NC}"
    exit 1
fi

echo -e "${GREEN}========================================${NC}"


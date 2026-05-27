#!/bin/bash
# QHW MEDSPA AI Agent - Database Backup Script

set -e

# Configuration
APP_DIR="/home/ubuntu/qhw_medspa_ai_agent"
BACKUP_DIR="/home/ubuntu/qhw_medspa_ai_agent/backups"
DB_FILE="$APP_DIR/instance/qhw_medspa.db"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/qhw_medspa_backup_$TIMESTAMP.db"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Database Backup${NC}"
echo -e "${GREEN}========================================${NC}"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Check if database exists
if [ ! -f "$DB_FILE" ]; then
    echo -e "${YELLOW}Database file not found: $DB_FILE${NC}"
    exit 1
fi

# Create backup
echo -e "${GREEN}Creating backup...${NC}"
cp "$DB_FILE" "$BACKUP_FILE"

# Compress backup
echo -e "${GREEN}Compressing backup...${NC}"
gzip "$BACKUP_FILE"
BACKUP_FILE="${BACKUP_FILE}.gz"

# Get file size
SIZE=$(du -h "$BACKUP_FILE" | cut -f1)

echo -e "${GREEN}✅ Backup created successfully${NC}"
echo -e "${GREEN}File: $BACKUP_FILE${NC}"
echo -e "${GREEN}Size: $SIZE${NC}"

# Keep only last 30 backups
echo -e "${GREEN}Cleaning old backups...${NC}"
cd "$BACKUP_DIR"
ls -t qhw_medspa_backup_*.db.gz | tail -n +31 | xargs -r rm
REMAINING=$(ls -1 qhw_medspa_backup_*.db.gz 2>/dev/null | wc -l)
echo -e "${GREEN}Backups retained: $REMAINING${NC}"

echo -e "${GREEN}========================================${NC}"


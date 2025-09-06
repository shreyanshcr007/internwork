#!/bin/bash

# Run script for P4-Cursor Integration Docker container

echo "Starting P4-Cursor Integration Container..."

# Set your P4 and Cursor configuration
P4PORT="p4-2006.nvidia.com:2006"
P4USER="pratyushr"
P4CLIENT="NV-3VFKT3"
CURSOR_API_KEY="key_23282846e565bc4636deba7458a79245a3c5a8395c63b8fcc21caa430cedf666"
PROJECT_PATH="C:\Users\pratyushr\p4-cursor-demo\my-p4-project"

# Convert Windows path to Docker volume mount format
# Note: You may need to adjust this path based on your Docker Desktop settings
VOLUME_PATH="/c/Users/pratyushr/p4-cursor-demo/my-p4-project"

echo "P4 Server: $P4PORT"
echo "P4 User: $P4USER"
echo "P4 Client: $P4CLIENT"
echo "Project Path: $PROJECT_PATH"
echo ""

# Run the container
docker run -it --rm \
    -v "$VOLUME_PATH":/app \
    -e P4PORT="$P4PORT" \
    -e P4USER="$P4USER" \
    -e P4CLIENT="$P4CLIENT" \
    -e CURSOR_API_KEY="$CURSOR_API_KEY" \
    p4-cursor-cli:latest

echo "Container stopped."

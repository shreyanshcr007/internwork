#!/bin/bash

# Build script for P4-Cursor Integration Docker container

echo "Building P4-Cursor Integration Docker image..."

# Build the Docker image
docker build -f Dockerfile.cursor-agent -t p4-cursor-cli:latest .

if [ $? -eq 0 ]; then
    echo "✅ P4-Cursor Docker image built successfully!"
    echo "Image: p4-cursor-cli:latest"
    echo ""
    echo "To run the container:"
    echo "./run-p4-cursor.sh"
else
    echo "❌ Failed to build P4-Cursor Docker image"
    exit 1
fi

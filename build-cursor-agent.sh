#!/bin/bash

# Build script for Cursor Agent Docker image

echo "Building Cursor Agent Docker image..."

# Build the Docker image
docker build -f Dockerfile.cursor-agent -t cursor-agent:latest .

if [ $? -eq 0 ]; then
    echo "✅ Cursor Agent Docker image built successfully!"
    echo "Image: cursor-agent:latest"
else
    echo "❌ Failed to build Cursor Agent Docker image"
    exit 1
fi

echo "You can now run the SRE AI Nexus application with Docker support."

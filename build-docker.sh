#!/bin/bash

# Build Cursor Agent Docker Image
echo "Building Cursor Agent Docker image..."

# Build the Docker image
docker build -f Dockerfile.cursor-agent -t cursor-agent:latest .

if [ $? -eq 0 ]; then
    echo "✅ Cursor Agent Docker image built successfully!"
    echo "Image: cursor-agent:latest"
    echo ""
    echo "You can now run the SRE AI Nexus application with Docker support."
    echo ""
    echo "To test the image:"
    echo "docker run --rm -e REQUEST_ID=test-123 -e WORKSPACE_PATH=/workspaces/test cursor-agent:latest"
else
    echo "❌ Failed to build Cursor Agent Docker image"
    exit 1
fi

"""
SRE AI Nexus Service Starter
Starts both backend API and frontend services
"""

import subprocess
import time
import sys
import os
from threading import Thread

def start_backend():
    """Start the backend API service"""
    print("Starting Backend API Service on port 8000...")
    os.chdir("src/backend")
    subprocess.run([sys.executable, "main.py"])

def start_frontend():
    """Start the frontend service"""
    print("Starting Frontend Service on port 3000...")
    time.sleep(2)  # Wait for backend to start
    os.chdir("src/frontend")
    subprocess.run([sys.executable, "main.py"])

if __name__ == "__main__":
    print("🚀 Starting SRE AI Nexus Services...")
    print("Backend API: http://localhost:8000")
    print("Frontend UI: http://localhost:3000")
    print("Press Ctrl+C to stop all services")
    
    # Start backend in a separate thread
    backend_thread = Thread(target=start_backend)
    backend_thread.daemon = True
    backend_thread.start()
    
    # Start frontend in main thread
    try:
        start_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Stopping all services...")
        sys.exit(0)

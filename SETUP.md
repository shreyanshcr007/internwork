# SRE AI Nexus Setup Guide

## 🔧 Configuration Required

### 1. **Edit `config.py`**
Replace the placeholder values with your actual configuration:

```python
# Perforce Configuration
P4_SERVER = "your-perforce-server:1666"  # e.g., "p4.company.com:1666"
P4_USER = "your-perforce-username"       # e.g., "john.doe"
P4_PASSWORD = "your-perforce-password"   # Optional: for automated login

# Cursor API Configuration
CURSOR_API_KEY = "your-cursor-api-key"   # Get from Cursor settings
CURSOR_API_URL = "https://api.cursor.sh" # Cursor API endpoint
CURSOR_MODEL = "gpt-4"                   # Model to use

# Docker Configuration
CURSOR_AGENT_IMAGE = "your-cursor-agent:latest"  # Your custom Docker image
```

### 2. **Build Cursor Agent Docker Image**
```bash
# Build the Cursor Agent image
docker build -f Dockerfile.cursor-agent -t your-cursor-agent:latest .
```

### 3. **Perforce Setup**
- Ensure Perforce server is accessible
- User has proper permissions
- Workspace creation permissions

### 4. **Cursor API Setup**
- Get API key from Cursor settings
- Ensure API access is enabled
- Configure rate limits if needed

## 🚀 Production Deployment

### Environment Variables
```bash
export P4_SERVER="p4.company.com:1666"
export P4_USER="nexus-user"
export CURSOR_API_KEY="your-api-key"
export CURSOR_AGENT_IMAGE="your-cursor-agent:latest"
```

### Docker Compose (Optional)
```yaml
version: '3.8'
services:
  nexus:
    build: .
    ports:
      - "8000:8000"
    environment:
      - P4_SERVER=${P4_SERVER}
      - P4_USER=${P4_USER}
      - CURSOR_API_KEY=${CURSOR_API_KEY}
    volumes:
      - ./workspaces:/workspaces
```

## 🔍 Testing

1. **Start the server:**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

2. **Test endpoints:**
   ```bash
   curl http://localhost:8000/api/requests
   ```

3. **Submit a test request** through the UI

## 📝 Notes

- The system works in "mock mode" if Docker/Perforce are not available
- All requests are stored locally in `/requests/` directory
- Check server logs for detailed workflow information

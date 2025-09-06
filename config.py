# SRE AI Nexus Configuration
# Replace these placeholders with your actual values

# Perforce Configuration
P4_SERVER = "p4-2006.nvidia.com:2006"  # e.g., "p4.company.com:1666"
P4_USER = "pratyushr"       # e.g., "john.doe"
P4CLIENT = "NV-3VFKT3"      # Your P4 client workspace name
#P4_PASSWORD = "your-perforce-password"   # Optional: for automated login

# Cursor API Configuration
CURSOR_API_KEY = "key_23282846e565bc4636deba7458a79245a3c5a8395c63b8fcc21caa430cedf666"   # Your Cursor API key
CURSOR_API_URL = "https://api.cursor.com" # Cursor API endpoint
CURSOR_MODEL = "gpt-4"                   # Model to use

# GitHub Repository for Cursor API (required for Background Agent API)
GITHUB_REPO = "https://github.com/microsoft/vscode"  # Public repo for API compatibility
# GITHUB_REPO = "https://github.com/YOUR_USERNAME/YOUR_REPO"  # Use your own repo if you have one

# Docker Configuration
CURSOR_AGENT_IMAGE = "cursor-agent:latest"  # Your custom Docker image
DOCKER_NETWORK = "nexus-network"                 # Docker network name

# Workspace Configuration
WORKSPACE_BASE_PATH = "/workspaces"              # Base path for workspaces
MAX_CONCURRENT_REQUESTS = 10                     # Max parallel requests

# Security Configuration
SECRET_KEY = "Sc547_fN5oGrs2LLhCMk4scEOlaOBF_FqasWQ-1zq58"  # Cryptographically secure JWT secret key
ALLOWED_ORIGINS = ["http://localhost:8000"]      # CORS origins

# Logging Configuration
LOG_LEVEL = "INFO"                               # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "nexus.log"                           # Log file path

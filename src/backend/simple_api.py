"""
Simple Backend API for testing
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from pydantic import BaseModel
import json
import os
from datetime import datetime
import uuid

app = FastAPI(title="SRE AI Nexus API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="../frontend/static"), name="static")
templates = Jinja2Templates(directory="../frontend/templates")

# Data models
class NexusRequest(BaseModel):
    project_title: str
    sre_task: str
    system_type: str
    change_type: str
    prompt_input: str

# Global storage
requests_storage = {}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main HTML page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/submit-request")
async def submit_request(request: NexusRequest):
    """Submit a new request"""
    try:
        # Generate unique request ID
        request_id = f"REQ-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        
        # Prepare request data
        request_data = {
            "id": request_id,
            "project_title": request.project_title,
            "sre_task": request.sre_task,
            "system_type": request.system_type,
            "change_type": request.change_type,
            "prompt_input": request.prompt_input,
            "status": "processing",
            "created_at": datetime.now().isoformat(),
            "cursor_status": "awaiting_answers"
        }
        
        # Store request
        requests_storage[request_id] = request_data
        
        print(f"Request submitted successfully: {request_id}")
        return {"success": True, "request_id": request_id}
        
    except Exception as e:
        print(f"Error submitting request: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/requests")
async def get_requests():
    """Get all requests"""
    return {"requests": list(requests_storage.values())}

@app.get("/api/request/{request_id}")
async def get_request(request_id: str):
    """Get specific request details"""
    if request_id not in requests_storage:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return requests_storage[request_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

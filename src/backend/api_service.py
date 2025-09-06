"""
SRE AI Nexus Backend API Service
Handles HTTP requests and coordinates with the agent service
"""

import asyncio
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from pydantic import BaseModel
import sys
import os

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.agents.agent_service import AgentService
from config import *


# Data models
class NexusRequest(BaseModel):
    project_title: str
    sre_task: str
    system_type: str
    change_type: str
    prompt_input: str


class CursorQuestion(BaseModel):
    question: str
    timestamp: str
    answered: bool = False


class CursorResponse(BaseModel):
    request_id: str
    answer: str


# Initialize FastAPI app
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

# Initialize services
agent_service = AgentService()

# Global storage (in production, use a proper database)
requests_storage: Dict[str, Dict] = {}
cursor_questions: Dict[str, List[Dict]] = {}


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main HTML page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/submit-request")
async def submit_request(request: NexusRequest):
    """Submit a new request to the agent"""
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
        
        # Save to file
        await save_request_to_file(request_data)
        
        # Start agent workflow asynchronously
        asyncio.create_task(start_agent_workflow(request_data))
        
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


@app.get("/api/request/{request_id}/questions")
async def get_cursor_questions(request_id: str):
    """Get Cursor questions for a request"""
    if request_id not in cursor_questions:
        # Generate initial questions if not exists
        await generate_initial_questions(request_id)
    
    return {"questions": cursor_questions.get(request_id, [])}


@app.post("/api/request/{request_id}/answer")
async def submit_cursor_answer(request_id: str, response: CursorResponse):
    """Submit answer to Cursor question"""
    try:
        if request_id not in requests_storage:
            raise HTTPException(status_code=404, detail="Request not found")
        
        # Store the answer
        if request_id not in cursor_questions:
            cursor_questions[request_id] = []
        
        # Add user answer
        cursor_questions[request_id].append({
            "question": f"User Answer: {response.answer}",
            "timestamp": datetime.now().isoformat(),
            "answered": True
        })
        
        # Continue Cursor workflow
        asyncio.create_task(continue_cursor_workflow(request_id, response.answer))
        
        return {"success": True, "message": "Answer submitted successfully"}
        
    except Exception as e:
        print(f"Error submitting answer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/request/{request_id}/status")
async def get_request_status(request_id: str):
    """Get real-time status of a request"""
    if request_id not in requests_storage:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return {
        "request_id": request_id,
        "status": requests_storage[request_id].get("status", "unknown"),
        "cursor_status": requests_storage[request_id].get("cursor_status", "unknown"),
        "timestamp": datetime.now().isoformat()
    }


# Background tasks
async def start_agent_workflow(request_data: Dict):
    """Start the agent workflow for a request"""
    try:
        request_id = request_data["id"]
        
        # Update status
        requests_storage[request_id]["status"] = "agent_processing"
        
        # Start agent workflow
        await agent_service.start_agent_workflow(request_data)
        
        # Generate context prompt
        context_prompt = agent_service.generate_context_prompt(request_data)
        requests_storage[request_id]["context_prompt"] = context_prompt
        
        # Update status
        requests_storage[request_id]["status"] = "cursor_processing"
        requests_storage[request_id]["cursor_status"] = "awaiting_answers"
        
        print(f"Agent workflow completed for request: {request_id}")
        
    except Exception as e:
        print(f"Error in agent workflow: {e}")
        if request_id in requests_storage:
            requests_storage[request_id]["status"] = "error"
            requests_storage[request_id]["error"] = str(e)


async def continue_cursor_workflow(request_id: str, answer: str):
    """Continue Cursor workflow after receiving answer"""
    try:
        # Update status
        requests_storage[request_id]["cursor_status"] = "processing_answer"
        
        # Continue with agent service
        result = await agent_service.continue_cursor_workflow(request_id, answer)
        
        # Update status
        requests_storage[request_id]["cursor_status"] = "completed"
        requests_storage[request_id]["status"] = "completed"
        
        print(f"Cursor workflow completed for request: {request_id}")
        
    except Exception as e:
        print(f"Error continuing Cursor workflow: {e}")
        requests_storage[request_id]["cursor_status"] = "error"


async def generate_initial_questions(request_id: str):
    """Generate initial Cursor questions for a request"""
    if request_id not in requests_storage:
        return
    
    request_data = requests_storage[request_id]
    
    # Generate contextual questions
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    change_type = request_data.get('change_type', 'Core Logic')
    project_title = request_data.get('project_title', 'Project')
    
    questions = [
        f"I see you're working on '{project_title}' - a {sre_task} for {system_type}. What specific functionality do you need?",
        f"For this {change_type.lower()} implementation, are there any existing {system_type} configurations or patterns I should follow?",
        f"What's the expected scale and performance requirements for this {sre_task}?",
        f"Are there any specific error handling, logging, or monitoring requirements for this {system_type} system?",
        f"Do you have any compliance or security requirements I should consider for this {sre_task}?"
    ]
    
    # Store questions
    cursor_questions[request_id] = [
        {
            "question": q,
            "timestamp": datetime.now().isoformat(),
            "answered": False
        }
        for q in questions
    ]


async def save_request_to_file(request_data: Dict):
    """Save request data to a JSON file"""
    try:
        # Create requests directory if it doesn't exist
        requests_dir = "../frontend/requests"
        os.makedirs(requests_dir, exist_ok=True)
        
        # Save to file
        filename = f"{request_data['id']}.json"
        filepath = os.path.join(requests_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(request_data, f, indent=2)
        
        print(f"Request saved to file: {filepath}")
        
    except Exception as e:
        print(f"Error saving request to file: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
SRE AI Nexus - Complete Application
Combines frontend UI with backend API functionality
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import json
import requests
        
import os
import uuid
import asyncio
from datetime import datetime
import sys

# Add the project root to the path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

try:
    from config import CURSOR_API_KEY, CURSOR_API_URL, CURSOR_MODEL
except ImportError:
    print("Warning: Could not import config. Using fallback values.")
    CURSOR_API_KEY = "your-api-key-here"
    CURSOR_API_URL = "https://api.openai.com/v1"
    CURSOR_MODEL = "gpt-3.5-turbo"

app = FastAPI(title="SRE AI Nexus", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Data models
class NexusRequest(BaseModel):
    project_title: str
    sre_task: str
    system_type: str
    change_type: str
    prompt_input: str

class CursorResponse(BaseModel):
    request_id: str
    answer: str

# Global storage
requests_storage = {}
cursor_questions = {}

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
        
        # Save to file
        await save_request_to_file(request_data)
        
        # Start agent workflow asynchronously
        asyncio.create_task(start_agent_workflow(request_data))
        
        print(f"Request submitted successfully: {request_id}")
        print(f"Returning response: {{'success': True, 'request_id': '{request_id}'}}")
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
        
        # Generate Cursor AI response with P4 context
        cursor_response = await generate_cursor_response_with_p4(request_id, response.answer)
        cursor_questions[request_id].append({
            "question": cursor_response,
            "timestamp": datetime.now().isoformat(),
            "answered": False
        })
        
        # Continue Cursor workflow
        asyncio.create_task(continue_cursor_workflow(request_id, response.answer))
        
        return {"success": True, "message": "Answer submitted successfully"}
        
    except Exception as e:
        print(f"Error submitting answer: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Background tasks
async def start_agent_workflow(request_data: dict):
    """Start the agent workflow for a request"""
    try:
        request_id = request_data["id"]
        
        # Update status
        requests_storage[request_id]["status"] = "agent_processing"
        
        # Simulate agent processing
        await asyncio.sleep(2)
        
        # Generate context prompt
        context_prompt = generate_context_prompt(request_data)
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
        
        # Simulate processing
        await asyncio.sleep(1)
        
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

async def generate_cursor_response_with_p4(request_id: str, user_answer: str) -> str:
    """Generate Cursor AI response using P4 context"""
    if request_id not in requests_storage:
        return "I understand your request. How can I help you further?"
    
    request_data = requests_storage[request_id]
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    project_title = request_data.get('project_title', 'Project')
    context_prompt = request_data.get('context_prompt', '')
    
    try:
        import requests
        from config import P4_SERVER, P4_USER, P4CLIENT
        
        print(f"Using Cursor API with P4 context...")
        print(f"P4 Server: {P4_SERVER}")
        print(f"P4 User: {P4_USER}")
        print(f"P4 Client: {P4CLIENT}")
        
        # Create P4-specific prompt
        p4_prompt = f"""
        You are an expert SRE engineer working with Perforce (P4) version control.
        
        P4 Environment:
        - Server: {P4_SERVER}
        - User: {P4_USER}
        - Client Workspace: {P4CLIENT}
        - Project: {project_title}
        - SRE Task: {sre_task}
        - System Type: {system_type}
        
        Project Context:
        {context_prompt}
        
        User's Request: {user_answer}
        
        Please provide guidance that:
        1. Considers P4 version control best practices
        2. Includes P4 commands when relevant
        3. Addresses the SRE task for {system_type} systems
        4. Provides actionable steps for P4 workflow
        5. Considers the project context: {project_title}
        
        Respond as an experienced SRE engineer familiar with P4 workflows.
        """
        
        headers = {
            "Authorization": f"Bearer {CURSOR_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Use Cursor's Background Agent API with P4 context
        # Since Cursor only supports GitHub, we'll use a public repo but focus on P4 guidance
        agent_payload = {
            "prompt": {
                "text": p4_prompt
            },
            "source": {
                "repository": "https://github.com/microsoft/vscode",  # Public repo for context
                "ref": "main"
            }
        }
        
        print(f"Making Cursor Background Agent API call to: {CURSOR_API_URL}/v0/agents")
        print(f"Using P4 context: Server={P4_SERVER}, User={P4_USER}, Client={P4CLIENT}")
        print(f"Note: Using GitHub repo for API compatibility, but focusing on P4 workflows")
        
        response = requests.post(
            f"{CURSOR_API_URL}/v0/agents",
            headers=headers,
            json=agent_payload,
            timeout=30
        )
        
        print(f"P4-Cursor API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "Cursor P4 integration successful!")
        else:
            print(f"Cursor API error: {response.status_code} - {response.text}")
            # Fallback to P4-aware response
            return f"""
            I understand your request about '{user_answer}' for your {sre_task} project on {system_type}.
            
            P4 Context:
            - Server: {P4_SERVER}
            - Client: {P4CLIENT}
            - Project: {project_title}
            
            I can help you with:
            - P4 commands for version control
            - SRE automation scripts
            - {system_type} system configurations
            - Code generation with P4 integration
            
            What specific P4 workflow or SRE task would you like me to help with?
            """
        
    except Exception as e:
        print(f"Error calling P4-Cursor API: {e}")
        return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type} with P4 version control, I can help with code generation, P4 workflows, and SRE automation. What specific aspect would you like me to focus on?"

async def generate_cursor_response(request_id: str, user_answer: str) -> str:
    """Generate Cursor AI response using real AI API"""
    if request_id not in requests_storage:
        return "I understand your request. How can I help you further?"
    
    request_data = requests_storage[request_id]
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    project_title = request_data.get('project_title', 'Project')
    context_prompt = request_data.get('context_prompt', '')
    
    try:
        
        print(f"Using Cursor API Key: {CURSOR_API_KEY}...")
        print(f"Using Cursor API URL: {CURSOR_API_URL}")
        print(f"Using Model: {CURSOR_MODEL}")
        
        # Create the prompt for the AI
        ai_prompt = f"""
You are an expert SRE engineer helping with a {sre_task} project called '{project_title}' for {system_type} systems.

Project Context:
{context_prompt}

User's Question/Request: {user_answer}

Please provide a detailed, technical response that:
1. Directly addresses the user's request
2. Provides specific, actionable guidance
3. Considers the {system_type} environment and {sre_task} requirements
4. Includes relevant technical details and best practices
5. Is conversational but professional

Respond as if you're an experienced SRE engineer helping a colleague.
"""
        
        # Call the Cursor API directly
        headers = {
            "Authorization": f"Bearer {CURSOR_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": CURSOR_MODEL,
            "messages": [
                {"role": "system", "content": "You are an expert SRE engineer with deep knowledge of infrastructure, monitoring, automation, and best practices."},
                {"role": "user", "content": ai_prompt}
            ],
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        print(f"Making API call to: {CURSOR_API_URL}/v1/chat/completions")
        print(f"Using API key: {CURSOR_API_KEY[:10]}...")
        
        # Try Cursor's chat completions endpoint first
        response = requests.post(
            f"{CURSOR_API_URL}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        # If that fails, try Cursor's agent endpoint with P4 information
        if response.status_code != 200:
            print(f"Chat completions failed, trying agent endpoint with P4...")
            
            # Get P4 information from config
            from config import P4_SERVER, P4_USER, P4CLIENT
            p4_depot_path = f"//{P4CLIENT}/..." if 'P4CLIENT' in locals() else "//depot/..."
            
            agent_payload = {
                "prompt": {
                    "text": f"""
                    P4 Server: {P4_SERVER}
                    P4 User: {P4_USER}
                    P4 Depot Path: {p4_depot_path}
                    
                    {ai_prompt}
                    
                    Please help with this SRE task using the P4 repository context.
                    """
                },
                "source": {
                    "repository": f"p4://{P4_SERVER}/{p4_depot_path}",
                    "ref": "main"
                }
            }
            response = requests.post(
                f"{CURSOR_API_URL}/v0/agents",
                headers=headers,
                json=agent_payload,
                timeout=30
            )
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            print(f"Cursor API error: {response.status_code} - {response.text}")
            # Don't raise exception, return fallback response instead
            return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type}, I can help with code generation, architecture explanations, optimization, testing, and monitoring setup. What specific aspect would you like me to focus on?"
        
    except Exception as e:
        print(f"Error calling AI API: {e}")
        # Fallback to contextual response
        return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type}, I can help with code generation, architecture explanations, optimization, testing, and monitoring setup. What specific aspect would you like me to focus on?"

def generate_context_prompt(request_data: dict) -> str:
    """Generate context-rich prompt for Cursor"""
    project_title = request_data.get('project_title', 'Project')
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    change_type = request_data.get('change_type', 'Core Logic')
    prompt_input = request_data.get('prompt_input', '')
    
    context_prompt = f"""
# SRE AI Nexus Request Context

## Project Information
- **Project Title**: {project_title}
- **SRE Task**: {sre_task}
- **System Type**: {system_type}
- **Change Type**: {change_type}

## User Requirements
{prompt_input}

## Technical Specifications
- Target System: {system_type.lower()}-based infrastructure
- Implementation Type: {change_type.lower()}
- SRE Best Practices: Observability, reliability, maintainability
- Production-ready code with proper error handling and logging

## Cursor Rules & Context
- Follow SRE principles and best practices
- Implement comprehensive error handling
- Include proper logging and monitoring
- Ensure code is production-ready
- Add appropriate documentation
- Consider scalability and performance
"""
    return context_prompt

async def save_request_to_file(request_data: dict):
    """Save request data to a JSON file"""
    try:
        # Create requests directory if it doesn't exist
        requests_dir = "requests"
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
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
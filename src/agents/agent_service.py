"""
SRE AI Nexus Agent Service
Handles the core agent workflow including Perforce, Docker, and Cursor integration
"""

import asyncio
import json
import os
import uuid
import subprocess
from datetime import datetime
from typing import Dict, List, Optional
import docker
from config import *


class AgentService:
    def __init__(self):
        self.docker_client = None
        try:
            self.docker_client = docker.from_env()
        except Exception as e:
            print(f"Docker client not available: {e}")
    
    async def start_agent_workflow(self, request_data: Dict) -> str:
        """Start the complete agent workflow for a request"""
        request_id = request_data.get('id')
        print(f"Starting agent workflow for request: {request_id}")
        
        try:
            # Step 1: Create Perforce workspace
            workspace_name = await self.create_perforce_workspace(request_id)
            print(f"Created Perforce workspace: {workspace_name}")
            
            # Step 2: Launch Docker container
            container_id = await self.launch_docker_container(request_id)
            print(f"Launched Docker container: {container_id}")
            
            # Step 3: Sync Perforce repository
            await self.sync_perforce_repo(container_id, workspace_name)
            print(f"Synced Perforce repository")
            
            # Step 4: Generate context prompt
            context_prompt = self.generate_context_prompt(request_data)
            print(f"Generated context prompt")
            
            # Step 5: Call Cursor Agent CLI
            await self.call_cursor_agent_cli(request_id, request_data, context_prompt)
            print(f"Called Cursor Agent CLI")
            
            return request_id
            
        except Exception as e:
            print(f"Error in agent workflow: {e}")
            raise e
    
    async def create_perforce_workspace(self, request_id: str) -> str:
        """Create a new Perforce workspace"""
        workspace_name = f"nexus-req-{request_id.lower()}"
        
        # Create workspace directory
        workspace_path = os.path.join(WORKSPACE_BASE_PATH, workspace_name)
        os.makedirs(workspace_path, exist_ok=True)
        
        # Create workspace configuration file
        workspace_config = f"""
Client: {workspace_name}
Owner: {P4_USER}
Description: SRE AI Nexus workspace for request {request_id}
Root: {workspace_path}
Options: noallwrite noclobber nocompress unlocked nomodtime normdir
SubmitOptions: submitunchanged
LineEnd: local
View:
    //depot/... //{workspace_name}/...
"""
        
        config_file = os.path.join(workspace_path, "workspace.conf")
        with open(config_file, 'w') as f:
            f.write(workspace_config)
        
        print(f"Created Perforce workspace: {workspace_name}")
        return workspace_name
    
    async def launch_docker_container(self, request_id: str) -> str:
        """Launch Docker container for the request"""
        if not self.docker_client:
            # Mock container ID if Docker not available
            return f"mock-container-{request_id}"
        
        try:
            container = self.docker_client.containers.run(
                CURSOR_AGENT_IMAGE,
                command="/bin/bash",
                detach=True,
                name=f"nexus-agent-{request_id}",
                environment={
                    'P4PORT': P4_SERVER,
                    'P4USER': P4_USER,
                    'P4PASSWORD': P4_PASSWORD,
                    'REQUEST_ID': request_id,
                    'CURSOR_API_KEY': CURSOR_API_KEY
                },
                volumes={
                    WORKSPACE_BASE_PATH: {'bind': '/workspaces', 'mode': 'rw'},
                    '/tmp': {'bind': '/tmp', 'mode': 'rw'}
                },
                network_mode='host'
            )
            return container.id
        except Exception as e:
            print(f"Error launching Docker container: {e}")
            return f"mock-container-{request_id}"
    
    async def sync_perforce_repo(self, container_id: str, workspace_name: str):
        """Sync Perforce repository into the container"""
        if not self.docker_client or container_id.startswith("mock-"):
            print(f"Mock sync for workspace: {workspace_name}")
            return
        
        try:
            # Execute p4 sync inside the container
            container = self.docker_client.containers.get(container_id)
            result = container.exec_run(f"p4 -p {P4_SERVER} -u {P4_USER} sync //depot/...")
            print(f"Perforce sync result: {result}")
        except Exception as e:
            print(f"Error syncing Perforce repo: {e}")
    
    def generate_context_prompt(self, request_data: Dict) -> str:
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
    
    import requests

async def call_cursor_agent_cli(self, request_id: str, request_data: Dict, context_prompt: str):
    """Call Cursor API directly with the request context"""
    print(f"Calling Cursor API for request: {request_id}")

    url = f"{CURSOR_API_URL}/chat/completions"
    headers = {"Authorization": f"Bearer {CURSOR_API_KEY}"}
    data = {
        "model": CURSOR_MODEL,
        "messages": [
            {"role": "system", "content": "You are an SRE assistant integrated with Perforce."},
            {"role": "user", "content": context_prompt}
        ],
    }

    resp = requests.post(url, headers=headers, json=data)

    if resp.status_code != 200:
        raise Exception(f"Cursor API error {resp.status_code}: {resp.text}")

    result = resp.json()
    answer = result["choices"][0]["message"]["content"]

    return [answer]  # send back as list so UI still works

    
    async def continue_cursor_workflow(self, request_id: str, answer: str):
        """Continue Cursor workflow after receiving user answer"""
        print(f"Continuing Cursor workflow for request {request_id} with answer: {answer}")
        
        # Simulate Cursor processing the answer
        await asyncio.sleep(1)
        
        # Update status (this would be handled by the main service)
        return {"status": "processing", "message": "Processing your answer..."}

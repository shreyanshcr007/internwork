// Parse URL parameters
function getUrlParameters() {
    const hash = window.location.hash;
    const params = {};
    
    if (hash.includes('?')) {
        const queryString = hash.split('?')[1];
        const urlParams = new URLSearchParams(queryString);
        
        for (const [key, value] of urlParams) {
            params[key] = decodeURIComponent(value);
        }
    }
    
    return params;
}

// Page Navigation
async function showPage(pageId) {
    console.log('🔄 showPage called with pageId:', pageId);
    
    // Hide all pages
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));
    
    // Show selected page
    document.getElementById(pageId).classList.add('active');
    
    // Update active menu item
    const menuItems = document.querySelectorAll('.sidebar .menu ul li a');
    menuItems.forEach(item => item.classList.remove('active'));
    if (event && event.target) {
        event.target.classList.add('active');
    }
    
    // Handle P4 Review page
    if (pageId === 'page2') {
        console.log('🔄 Navigating to P4 Review page...');
        
        // Get parameters from URL
        const urlParams = getUrlParameters();
        console.log('🔄 URL parameters:', urlParams);
        
        if (urlParams.request_id) {
            // Use request ID from URL
            window.currentRequestId = urlParams.request_id;
            console.log('✅ Using request ID from URL:', urlParams.request_id);
            
            // Store form data from URL
            window.currentFormData = {
                project_title: urlParams.project_title || '',
                sre_task: urlParams.sre_task || '',
                system_type: urlParams.system_type || '',
                change_type: urlParams.change_type || ''
            };
            console.log('✅ Form data from URL:', window.currentFormData);
            
        } else {
            // Fallback: try to load latest request
            console.log('🔄 No request ID in URL, loading latest from backend...');
            await loadLatestRequest();
        }
        
        console.log('🔄 Final request ID:', window.currentRequestId);
        // Update the display
        updateRequestIdDisplay();
        
        // Generate context prompt with the data
        generateContextPrompt();
    }
}

// Update request ID display with current value
function updateRequestIdDisplay() {
    const displayElement = document.getElementById('request-id-display');
    if (!displayElement) {
        console.error('❌ Could not find request-id-display element!');
        return;
    }
    
    if (window.currentRequestId) {
        console.log('✅ Displaying existing request ID:', window.currentRequestId);
        displayElement.textContent = window.currentRequestId;
    } else {
        console.log('⚠️ No existing request ID, generating fallback display');
        const timestamp = new Date().getTime();
        const random = Math.floor(Math.random() * 1000);
        const requestId = `REQ-${new Date().getFullYear()}-${String(random).padStart(3, '0')}`;
        displayElement.textContent = requestId;
        console.log('⚠️ Generated fallback request ID:', requestId);
    }
}

// Generate unique request ID or use existing one (legacy function)
function generateRequestId() {
    updateRequestIdDisplay();
}

// Generate context-rich prompt based on form data or load from backend
async function generateContextPrompt() {
    const promptDisplay = document.getElementById('context-prompt-display');
    
    // If we have a current request ID, load from backend
    if (window.currentRequestId) {
        try {
            const response = await fetch(`/api/request/${window.currentRequestId}`);
            const requestData = await response.json();
            
            if (requestData.context_prompt) {
                // Display the context prompt from backend
                promptDisplay.innerHTML = `<pre>${requestData.context_prompt}</pre>`;
            } else {
                // Generate from form data if no backend prompt yet
                generatePromptFromFormData(requestData);
            }
            
            // Load Cursor questions if any
            await loadCursorQuestions(window.currentRequestId);
            
        } catch (error) {
            console.error('Error loading request data:', error);
            generatePromptFromFormData();
        }
    } else {
        // Generate from form data
        generatePromptFromFormData();
    }
}

function generatePromptFromFormData(requestData = null) {
    // Use form data from URL parameters if available
    const urlFormData = window.currentFormData || {};
    
    const projectTitle = requestData?.project_title || urlFormData.project_title || document.getElementById('project-title').value || 'Sample Project';
    const sreTask = requestData?.sre_task || urlFormData.sre_task || document.getElementById('sre-task').value || 'VRL Script';
    const systemType = requestData?.system_type || urlFormData.system_type || document.querySelector('input[name="system-type"]:checked')?.value || 'Linux';
    const changeType = requestData?.change_type || urlFormData.change_type || document.querySelector('input[name="change-type"]:checked')?.value || 'Core Logic';
    
    const promptDisplay = document.getElementById('context-prompt-display');
    
    let promptContent = `
        <p><strong>Project:</strong> ${projectTitle}</p>
        <p><strong>SRE Task:</strong> ${sreTask}</p>
        <p><strong>System:</strong> ${systemType}-based infrastructure</p>
        <p><strong>Change Type:</strong> ${changeType}</p>
        <p><strong>Requirements:</strong> Create a comprehensive ${sreTask} that implements ${changeType.toLowerCase()} for ${systemType} systems. The solution should be production-ready with proper error handling, logging, and monitoring capabilities.</p>
        <p><strong>Technical Specifications:</strong> The implementation should follow SRE best practices including observability, reliability, and maintainability standards.</p>
    `;
    
    promptDisplay.innerHTML = promptContent;
}

// Load latest request from backend (only if no current request ID exists)
async function loadLatestRequest() {
    try {
        console.log('🔄 Loading latest request from backend...');
        const response = await fetch('/api/requests');
        const data = await response.json();
        
        if (data.requests && data.requests.length > 0) {
            // Get the most recent request
            const latestRequest = data.requests[data.requests.length - 1];
            console.log('🔄 Found latest request:', latestRequest.id);
            
            // Only set if we don't already have a current request ID
            if (!window.currentRequestId) {
                window.currentRequestId = latestRequest.id;
                console.log('✅ Set current request ID to latest:', window.currentRequestId);
            } else {
                console.log('✅ Keeping existing request ID:', window.currentRequestId);
            }
        } else {
            console.log('🔄 No requests found in backend');
        }
    } catch (error) {
        console.error('Error loading latest request:', error);
    }
}

// Load Cursor questions from backend
async function loadCursorQuestions(requestId) {
    try {
        const response = await fetch(`/api/request/${requestId}/questions`);
        const data = await response.json();
        
        if (data.questions && data.questions.length > 0) {
            // Clear existing chat messages
            const chatContainer = document.getElementById('chat-container');
            chatContainer.innerHTML = '';
            
            // Add Cursor questions to chat
            data.questions.forEach(q => {
                if (!q.question.startsWith('User Answer:')) {
                    addMessageToChat('Cursor AI', q.question, 'cursor-message');
                }
            });
        }
    } catch (error) {
        console.error('Error loading Cursor questions:', error);
    }
}

// Copy request ID to clipboard
function copyRequestId() {
    const requestId = document.getElementById('request-id-display').textContent;
    navigator.clipboard.writeText(requestId).then(() => {
        const copyBtn = document.querySelector('.copy-btn');
        const originalText = copyBtn.textContent;
        copyBtn.textContent = 'Copied!';
        copyBtn.style.background = '#27ae60';
        
        setTimeout(() => {
            copyBtn.textContent = originalText;
            copyBtn.style.background = '#27ae60';
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy: ', err);
        alert('Failed to copy request ID');
    });
}

// Toggle form sections based on main option selection
function toggleFormSections() {
    const mainOption = document.querySelector('input[name="main-option"]:checked');
    const cursorCodeSection = document.getElementById('cursor-code-section');
    
    if (mainOption && mainOption.value === 'cursor-code') {
        cursorCodeSection.classList.remove('hidden');
    } else {
        cursorCodeSection.classList.add('hidden');
        // Reset form when hiding
        resetCursorCodeForm();
    }
}

// Reset cursor code form
function resetCursorCodeForm() {
    const form = document.getElementById('cursor-code-section');
    const inputs = form.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        if (input.type === 'radio' || input.type === 'checkbox') {
            input.checked = false;
        } else {
            input.value = '';
        }
    });
}

// Send message to chat
async function sendMessage() {
    const userInput = document.getElementById('user-message');
    const message = userInput.value.trim();
    
    if (!message) {
        alert('Please enter a message');
        return;
    }
    
    // Add user message to chat
    addMessageToChat('User', message, 'user-message');
    
    // Clear input
    userInput.value = '';
    
    // If we have a request ID, submit answer to backend
    if (window.currentRequestId) {
        try {
            const response = await fetch(`/api/request/${window.currentRequestId}/answer`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    request_id: window.currentRequestId,
                    answer: message
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Wait a moment then get updated questions
                setTimeout(async () => {
                    await loadCursorQuestions(window.currentRequestId);
                }, 2000);
            }
            
        } catch (error) {
            console.error('Error submitting answer:', error);
            // Fallback to simulated response
            setTimeout(() => {
                const response = generateCursorResponse(message);
                addMessageToChat('Cursor AI', response, 'cursor-message');
            }, 1000);
        }
    } else {
        // Simulate Cursor AI response if no request ID
        setTimeout(() => {
            const response = generateCursorResponse(message);
            addMessageToChat('Cursor AI', response, 'cursor-message');
        }, 1000);
    }
}

// Add message to chat container
function addMessageToChat(sender, content, messageClass) {
    const chatContainer = document.getElementById('chat-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${messageClass}`;
    
    const timestamp = new Date().toLocaleTimeString();
    
    messageDiv.innerHTML = `
        <div class="message-header">
            <span class="sender">${sender}</span>
            <span class="timestamp">${timestamp}</span>
        </div>
        <div class="message-content">${content}</div>
    `;
    
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Generate Cursor AI response
function generateCursorResponse(userMessage) {
    const lowerMessage = userMessage.toLowerCase();
    
    // More contextual responses based on the current request
    if (window.currentRequestId) {
        if (lowerMessage.includes('generate') || lowerMessage.includes('code')) {
            return 'Perfect! I\'ll generate the complete implementation for your project. This will include the main code, error handling, logging, and documentation. Let me start working on this now...';
        } else if (lowerMessage.includes('explain') || lowerMessage.includes('logic')) {
            return 'I\'ll break down the implementation logic step by step, explaining each component and how they work together. This will help you understand the architecture and design decisions.';
        } else if (lowerMessage.includes('optimize') || lowerMessage.includes('improve')) {
            return 'I\'ll analyze the current implementation and suggest optimizations for performance, readability, and maintainability. Let me review the code and provide specific recommendations.';
        } else if (lowerMessage.includes('test') || lowerMessage.includes('testing')) {
            return 'I\'ll create comprehensive test cases covering all scenarios including edge cases, error conditions, and integration tests. This will ensure your code is production-ready.';
        } else if (lowerMessage.includes('monitoring') || lowerMessage.includes('metrics')) {
            return 'Great question! I\'ll implement proper monitoring and metrics collection. This will include health checks, performance metrics, and alerting capabilities.';
        } else if (lowerMessage.includes('error') || lowerMessage.includes('logging')) {
            return 'I\'ll implement comprehensive error handling and logging. This includes structured logging, error categorization, and proper exception handling.';
        } else {
            return `I understand your request about "${userMessage}". I can help you with code generation, explanation, optimization, testing, monitoring, or any other specific requirements. What would you like me to focus on next?`;
        }
    } else {
        return 'I understand your request. I can help you with code generation, explanation, optimization, testing, or any other specific requirements. What would you like me to focus on?';
    }
}

// Handle quick actions
function quickAction(action) {
    const actions = {
        'generate': 'Please generate the complete code for this project.',
        'explain': 'Can you explain the logic and implementation approach?',
        'optimize': 'Please review and suggest optimizations for the current implementation.',
        'test': 'Create comprehensive test cases for this project.'
    };
    
    const userInput = document.getElementById('user-message');
    userInput.value = actions[action];
    
    // Automatically send the message
    sendMessage();
}

// Initialize request ID display on page load
function initializeRequestIdDisplay() {
    console.log('🔄 Initializing request ID display...');
    console.log('🔄 Current request ID on init:', window.currentRequestId);
    
    // Check localStorage for stored request ID
    const storedRequestId = localStorage.getItem('currentRequestId');
    if (storedRequestId && !window.currentRequestId) {
        window.currentRequestId = storedRequestId;
        console.log('✅ Restored request ID from localStorage on init:', storedRequestId);
    }
    
    // If we're on the P4 Review page, update the display
    const p4ReviewPage = document.getElementById('page2');
    if (p4ReviewPage && p4ReviewPage.classList.contains('active')) {
        console.log('🔄 P4 Review page is active, updating display...');
        updateRequestIdDisplay();
    }
}

// Handle hash changes (direct navigation)
window.addEventListener('hashchange', function() {
    console.log('🔄 Hash changed:', window.location.hash);
    const hash = window.location.hash;
    
    if (hash.startsWith('#page2')) {
        showPage('page2');
    } else if (hash.startsWith('#page1')) {
        showPage('page1');
    }
});

// Handle form submission
document.addEventListener('DOMContentLoaded', function() {
    console.log('🔄 DOM Content Loaded - Initializing...');
    
    // Check if we're already on a specific page from URL
    const hash = window.location.hash;
    if (hash.startsWith('#page2')) {
        showPage('page2');
    } else if (hash.startsWith('#page1')) {
        showPage('page1');
    } else {
        // Default to page 1
        showPage('page1');
    }
    
    const form = document.getElementById('projectForm');
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const mainOption = document.querySelector('input[name="main-option"]:checked');
        
        if (!mainOption) {
            alert('Please select an option (P4 Review or Cursor Code Creation)');
            return;
        }
        
        if (mainOption.value === 'p4-review') {
            // Navigate to P4 Review page
            showPage('page2');
            return;
        }
        
        // Validate cursor code creation form
        if (mainOption.value === 'cursor-code') {
            const projectTitle = document.getElementById('project-title').value.trim();
            const sreTask = document.getElementById('sre-task').value;
            const systemType = document.querySelector('input[name="system-type"]:checked');
            const changeType = document.querySelector('input[name="change-type"]:checked');
            const promptInput = document.getElementById('prompt-input').value.trim();
            
            if (!projectTitle) {
                alert('Please enter a project title');
                return;
            }
            
            if (!sreTask) {
                alert('Please select an SRE task');
                return;
            }
            
            if (!systemType) {
                alert('Please select a system type');
                return;
            }
            
            if (!changeType) {
                alert('Please select a change type');
                return;
            }
            
            if (!promptInput) {
                alert('Please enter a prompt for code creation');
                return;
            }
            
            // Show loading state
            const submitBtn = document.querySelector('.submit-btn');
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Submitting...';
            submitBtn.disabled = true;
            
            try {
                console.log('🚀 Submitting request to backend...');
                console.log('🚀 Form data:', {
                    project_title: projectTitle,
                    sre_task: sreTask,
                    system_type: systemType.value,
                    change_type: changeType.value,
                    prompt_input: promptInput
                });
                
                // Submit to backend
                const response = await fetch('/api/submit-request', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        project_title: projectTitle,
                        sre_task: sreTask,
                        system_type: systemType.value,
                        change_type: changeType.value,
                        prompt_input: promptInput
                    })
                });
                
                console.log('🚀 Response status:', response.status);
                
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                const result = await response.json();
                console.log('🚀 Response result:', result);
                
                if (result.success) {
                    console.log('✅ Request submitted successfully:', result.request_id);
                    
                    alert(`Request submitted successfully!\nRequest ID: ${result.request_id}\nRedirecting to P4 Review...`);
                    
                    // Navigate to P4 Review page with request ID in URL
                    const p4Url = `#page2?request_id=${result.request_id}&project_title=${encodeURIComponent(projectTitle)}&sre_task=${encodeURIComponent(sreTask)}&system_type=${encodeURIComponent(systemType.value)}&change_type=${encodeURIComponent(changeType.value)}`;
                    window.location.hash = p4Url;
                    
                    // Reset form
                    form.reset();
                    resetCursorCodeForm();
                } else {
                    alert('Error submitting request: ' + (result.message || 'Unknown error'));
                }
                
            } catch (error) {
                console.error('Error submitting request:', error);
                alert('Error submitting request: ' + error.message + '\nPlease check the console for details.');
            } finally {
                // Reset button state
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            }
        }
    });
});

// Auto-navigate to P4 Review if selected
document.addEventListener('change', function(e) {
    if (e.target.name === 'main-option' && e.target.value === 'p4-review') {
        // Small delay to ensure the change event completes
        setTimeout(() => {
            showPage('page2');
        }, 100);
    }
});

// Handle Enter key in user message textarea
document.addEventListener('keydown', function(e) {
    if (e.target.id === 'user-message' && e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Global function for debugging - can be called from browser console
window.debugRequestId = function() {
    console.log('🔍 DEBUG: Current request ID:', window.currentRequestId);
    console.log('🔍 DEBUG: Current form data:', window.currentFormData);
    console.log('🔍 DEBUG: URL parameters:', getUrlParameters());
    console.log('🔍 DEBUG: Current hash:', window.location.hash);
    console.log('🔍 DEBUG: Display element:', document.getElementById('request-id-display'));
    console.log('🔍 DEBUG: Display element text:', document.getElementById('request-id-display')?.textContent);
    updateRequestIdDisplay();
    console.log('🔍 DEBUG: After update - Display element text:', document.getElementById('request-id-display')?.textContent);
};

// Global function to manually set request ID for testing
window.setRequestId = function(requestId) {
    console.log('🔧 Manually setting request ID to:', requestId);
    window.currentRequestId = requestId;
    updateRequestIdDisplay();
    console.log('🔧 Request ID set successfully');
};

// Global function to simulate form submission for testing
window.simulateFormSubmission = function() {
    console.log('🧪 Simulating form submission...');
    window.currentRequestId = 'REQ-20250905-TEST123';
    localStorage.setItem('currentRequestId', 'REQ-20250905-TEST123');
    console.log('🧪 Set test request ID:', window.currentRequestId);
    showPage('page2');
};

// Global function to clear stored request ID
window.clearRequestId = function() {
    console.log('🧹 Clearing request ID...');
    window.currentRequestId = null;
    localStorage.removeItem('currentRequestId');
    updateRequestIdDisplay();
    console.log('🧹 Request ID cleared');
};

// Global function to check localStorage
window.checkLocalStorage = function() {
    const stored = localStorage.getItem('currentRequestId');
    console.log('🔍 localStorage currentRequestId:', stored);
    console.log('🔍 window.currentRequestId:', window.currentRequestId);
    return stored;
};

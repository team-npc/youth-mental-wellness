// Mental Wellness AI - Enhanced ChatGPT-style Interface
console.log('Loading enhanced mental wellness app...');

// Global state
let isAuthenticated = false;
let trialQueriesRemaining = 3;
let currentUser = null;
let sidebarOpen = false;

// Authentication functions
window.showLoginModal = function() {
    console.log('Redirecting to sign-in page...');
    window.location.href = '/signin';
};

window.closeModal = function(modalId) {
    console.log('closeModal called with:', modalId);
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
        console.log('Modal closed:', modalId);
    }
};

// Chat interface functions
window.showChatInterface = function(event) {
    console.log('showChatInterface called');
    if (event) {
        event.preventDefault();
    }
    
    const welcomeSection = document.getElementById('welcomeSection');
    const chatInterface = document.getElementById('chatInterface');
    
    if (welcomeSection) welcomeSection.style.display = 'none';
    if (chatInterface) {
        chatInterface.style.display = 'flex';
        console.log('Chat interface shown');
        
        // Initialize chat interface
        initializeChatInterface();
        
        // Focus on message input
        const messageInput = document.getElementById('messageInput');
        if (messageInput) {
            setTimeout(() => messageInput.focus(), 100);
        }
    } else {
        console.error('Chat interface elements not found');
    }
};

// Initialize chat interface
function initializeChatInterface() {
    updateAuthStatus();
    setupInputListeners();
    scrollToBottom();
}

// Update authentication status display
function updateAuthStatus() {
    const authStatus = document.getElementById('authStatus');
    const trialInfo = document.getElementById('trialInfo');
    const userInfo = document.getElementById('userInfo');
    const remainingQueries = document.getElementById('remainingQueries');
    
    if (!authStatus) return;
    
    if (isAuthenticated) {
        if (trialInfo) trialInfo.style.display = 'none';
        if (userInfo) {
            userInfo.style.display = 'flex';
            const userName = document.getElementById('userName');
            if (userName && currentUser) {
                userName.textContent = currentUser.name || 'User';
            }
        }
    } else {
        if (trialInfo) trialInfo.style.display = 'flex';
        if (userInfo) userInfo.style.display = 'none';
        if (remainingQueries) {
            remainingQueries.textContent = trialQueriesRemaining;
        }
    }
}

// Sidebar functions
window.toggleSidebar = function() {
    const sidebar = document.getElementById('chatSidebar');
    const overlay = document.querySelector('.sidebar-overlay');
    
    if (!sidebar) return;
    
    sidebarOpen = !sidebarOpen;
    
    if (window.innerWidth <= 768) {
        sidebar.classList.toggle('open', sidebarOpen);
        
        if (!overlay) {
            const newOverlay = document.createElement('div');
            newOverlay.className = 'sidebar-overlay';
            newOverlay.addEventListener('click', closeSidebar);
            document.body.appendChild(newOverlay);
        }
        
        document.querySelector('.sidebar-overlay').classList.toggle('active', sidebarOpen);
    }
};

function closeSidebar() {
    const sidebar = document.getElementById('chatSidebar');
    const overlay = document.querySelector('.sidebar-overlay');
    
    if (sidebar) sidebar.classList.remove('open');
    if (overlay) overlay.classList.remove('active');
    sidebarOpen = false;
}

// Input handling functions
function setupInputListeners() {
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    
    if (!messageInput || !sendButton) return;
    
    // Input event listeners
    messageInput.addEventListener('input', function() {
        updateSendButton();
        updateCharCount();
        autoResize(this);
    });
    
    messageInput.addEventListener('keydown', function(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            if (!sendButton.disabled) {
                window.sendMessage();
            }
        }
    });
    
    sendButton.addEventListener('click', () => {
        if (!sendButton.disabled) {
            window.sendMessage();
        }
    });
    
    // Initial setup
    updateSendButton();
    updateCharCount();
}

function updateSendButton() {
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    
    if (!messageInput || !sendButton) return;
    
    const hasContent = messageInput.value.trim().length > 0;
    const canSend = hasContent && (isAuthenticated || trialQueriesRemaining > 0);
    
    sendButton.disabled = !canSend;
}

function updateCharCount() {
    const messageInput = document.getElementById('messageInput');
    const charCount = document.getElementById('charCount');
    
    if (!messageInput || !charCount) return;
    
    const count = messageInput.value.length;
    charCount.textContent = count;
    
    // Change color when approaching limit
    if (count > 1800) {
        charCount.style.color = 'var(--error-color)';
    } else if (count > 1500) {
        charCount.style.color = 'var(--warning-color)';
    } else {
        charCount.style.color = 'var(--text-muted)';
    }
}

function autoResize(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

window.startChat = function() {
    console.log('startChat called');
    window.showChatInterface();
};

window.sendMessage = async function() {
    console.log('sendMessage called');
    const messageInput = document.getElementById('messageInput');
    if (!messageInput) {
        console.error('Message input not found');
        return;
    }
    
    const message = messageInput.value.trim();
    if (!message) {
        console.log('Empty message, not sending');
        return;
    }
    
    // Check trial limitations
    if (!isAuthenticated && trialQueriesRemaining <= 0) {
        addMessageToUI({
            role: 'assistant',
            content: 'You\'ve reached the limit for trial access. Please sign in to continue unlimited conversations with MindMitra.',
            timestamp: new Date(),
            is_trial_limit: true
        });
        return;
    }
    
    // Clear input and add user message
    messageInput.value = '';
    updateSendButton();
    updateCharCount();
    
    addMessageToUI({
        role: 'user',
        content: message,
        timestamp: new Date()
    });
    
    showTypingIndicator(true);
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                message,
                is_authenticated: isAuthenticated,
                trial_queries_remaining: trialQueriesRemaining
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to get response');
        }
        
        const data = await response.json();
        showTypingIndicator(false);
        
        // Update trial count if not authenticated
        if (!isAuthenticated && !data.off_topic) {
            trialQueriesRemaining = Math.max(0, trialQueriesRemaining - 1);
            updateAuthStatus();
        }
        
        addMessageToUI({
            role: 'assistant',
            content: data.response,
            timestamp: new Date(),
            is_crisis: data.is_crisis,
            off_topic: data.off_topic
        });
        
        if (data.is_crisis) {
            showCrisisModal(data);
        }
        
    } catch (error) {
        showTypingIndicator(false);
        console.error('Failed to send message:', error);
        alert('Failed to send message: ' + error.message);
    }
};

window.sendQuickMessage = function(message) {
    console.log('sendQuickMessage called with:', message);
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.value = message;
        window.sendMessage();
    }
};

window.newConversation = function() {
    console.log('newConversation called');
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages) {
        // Keep only the initial AI message
        const messages = chatMessages.querySelectorAll('.message');
        messages.forEach((msg, index) => {
            if (index > 0) { // Keep first message (AI greeting)
                msg.remove();
            }
        });
    }
    
    // Focus on input
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.focus();
    }
};

window.showResources = function() {
    console.log('showResources called');
    const modal = document.getElementById('resourcesModal');
    if (modal) {
        modal.style.display = 'flex';
    }
};

window.toggleUserDropdown = function() {
    console.log('toggleUserDropdown called');
    const dropdown = document.getElementById('userDropdown');
    if (dropdown) {
        dropdown.classList.toggle('show');
    }
};

window.showChatHistory = function() {
    console.log('showChatHistory called');
    alert('Chat history feature coming soon!');
};

window.showUserProfile = function() {
    console.log('showUserProfile called');
    alert('User profile feature coming soon!');
};

window.signOut = function() {
    console.log('signOut called');
    alert('Sign out feature coming soon!');
};

window.signInWithGoogle = function() {
    console.log('signInWithGoogle called');
    alert('Google sign in feature coming soon!');
};

window.switchAuthTab = function(tab) {
    console.log('switchAuthTab called with:', tab);
    const signinForm = document.getElementById('signinForm');
    const signupForm = document.getElementById('signupForm');
    const tabButtons = document.querySelectorAll('.tab-btn');
        
    // Update tab buttons
    tabButtons.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    // Show/hide forms
    if (tab === 'signin') {
        if (signinForm) signinForm.style.display = 'flex';
        if (signupForm) signupForm.style.display = 'none';
    } else {
        if (signinForm) signinForm.style.display = 'none';
        if (signupForm) signupForm.style.display = 'flex';
    }
};

window.continueAnonymously = function() {
    console.log('continueAnonymously called');
    window.closeModal('loginModal');
    window.showChatInterface();
};

// Helper functions
function addMessageToUI(message) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const messageContainer = document.createElement('div');
    messageContainer.className = `message-container ${message.role === 'user' ? 'user-message' : 'ai-message'}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = message.role === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-brain"></i>';
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    // Handle special message types
    if (message.is_trial_limit) {
        content.className += ' trial-limit-message';
    }
    if (message.off_topic) {
        content.className += ' off-topic-message';
    }
    if (message.is_crisis) {
        content.className += ' crisis-message';
    }
    
    // Format message content
    const paragraphs = message.content.split('\n\n');
    content.innerHTML = paragraphs.map(p => `<p>${escapeHtml(p)}</p>`).join('');
    
    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = formatTime(message.timestamp);
    
    bubble.appendChild(content);
    bubble.appendChild(time);
    
    messageContainer.appendChild(avatar);
    messageContainer.appendChild(bubble);
    
    chatMessages.appendChild(messageContainer);
    scrollToBottom();
}

// Additional chat functions
window.newConversation = function() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    // Clear existing messages except welcome
    const messages = chatMessages.querySelectorAll('.message-container:not(.welcome-message)');
    messages.forEach(msg => msg.remove());
    
    // Reset trial count if needed
    if (!isAuthenticated) {
        trialQueriesRemaining = 3;
        updateAuthStatus();
    }
    
    console.log('New conversation started');
};

window.clearChat = function() {
    if (confirm('Are you sure you want to clear this conversation?')) {
        window.newConversation();
    }
};

window.signOut = function() {
    isAuthenticated = false;
    currentUser = null;
    trialQueriesRemaining = 3;
    updateAuthStatus();
    console.log('User signed out');
};

window.sendQuickMessage = function(message) {
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.value = message;
        updateSendButton();
        updateCharCount();
        messageInput.focus();
    }
};

// Show/hide typing indicator
function showTypingIndicator(show) {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.style.display = show ? 'flex' : 'none';
        if (show) {
            scrollToBottom();
        }
    }
}

// Scroll to bottom of chat
function scrollToBottom() {
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages) {
        setTimeout(() => {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }, 100);
    }
}

function showCrisisModal(data) {
    const modal = document.getElementById('crisisModal');
    const content = document.getElementById('crisisContent');
    
    if (modal && content) {
        content.innerHTML = `
            <p><strong>We're here to help.</strong></p>
            <p>${data.response}</p>
        `;
        modal.style.display = 'flex';
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTime(timestamp) {
    if (!timestamp) return 'Now';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Setup event listeners when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, setting up event listeners...');
    
    // Message input handling
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    
    if (messageInput) {
        messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                window.sendMessage();
            }
        });
        
        messageInput.addEventListener('input', (e) => {
            const textarea = e.target;
            textarea.style.height = 'auto';
            textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
        });
    }
    
    if (sendButton) {
        sendButton.addEventListener('click', () => window.sendMessage());
    }
    
    // Close modal when clicking outside
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            window.closeModal(e.target.id);
        }
    });
    
    // Setup close buttons
    document.querySelectorAll('.close-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const modal = e.target.closest('.modal');
            if (modal) {
                window.closeModal(modal.id);
            }
        });
    });
    
    console.log('Simple app setup complete');
});

console.log('Simple app loaded successfully');
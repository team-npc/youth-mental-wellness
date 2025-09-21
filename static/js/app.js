// Mental Wellness AI - Frontend JavaScript

class MentalWellnessChat {
    constructor() {
        this.isTyping = false;
        this.messageHistory = [];
        this.sessionId = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.adjustTextareaHeight();
    }

    setupEventListeners() {
        // Message input handlers
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');

        if (messageInput) {
            messageInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                } else if (e.key === 'Enter' && e.shiftKey) {
                    // Allow new line
                    return;
                }
            });

            messageInput.addEventListener('input', () => {
                this.adjustTextareaHeight();
                this.updateSendButton();
            });
        }

        if (sendButton) {
            sendButton.addEventListener('click', () => this.sendMessage());
        }

        // Auto-scroll chat messages
        const chatMessages = document.getElementById('chatMessages');
        if (chatMessages) {
            chatMessages.addEventListener('DOMNodeInserted', () => {
                this.scrollToBottom();
            });
        }

        // Handle window resize
        window.addEventListener('resize', () => {
            this.scrollToBottom();
        });
    }

    adjustTextareaHeight() {
        const textarea = document.getElementById('messageInput');
        if (textarea) {
            textarea.style.height = 'auto';
            textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
        }
    }

    updateSendButton() {
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        
        if (messageInput && sendButton) {
            const hasMessage = messageInput.value.trim().length > 0;
            sendButton.disabled = !hasMessage || this.isTyping;
        }
    }

    async sendMessage() {
        const messageInput = document.getElementById('messageInput');
        if (!messageInput || this.isTyping) return;

        const message = messageInput.value.trim();
        if (!message) return;

        // Clear input and adjust height
        messageInput.value = '';
        this.adjustTextareaHeight();
        this.updateSendButton();

        // Add user message to chat
        this.addMessage(message, 'user');
        this.showTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'same-origin',
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();
            
            this.hideTypingIndicator();
            
            if (data.error) {
                this.addMessage(`I apologize, but I encountered an error: ${data.error}`, 'ai', {
                    isError: true,
                    emergencyContacts: data.emergency_contacts
                });
            } else {
                this.handleAIResponse(data);
            }

        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTypingIndicator();
            this.addMessage(
                "I'm sorry, I'm having trouble connecting right now. Please try again in a moment. If you're in crisis, please contact emergency services or a crisis helpline immediately.",
                'ai',
                { isError: true }
            );
        }
    }

    handleAIResponse(data) {
        // Store session ID
        if (data.session_id) {
            this.sessionId = data.session_id;
        }

        // Handle crisis situations
        if (data.is_crisis || data.requires_immediate_help) {
            this.showCrisisModal(data);
        }

        // Add AI response
        this.addMessage(data.response, 'ai', {
            moodLevel: data.mood_level,
            intensity: data.intensity,
            confidence: data.confidence,
            recommendations: data.recommendations,
            copingStrategies: data.coping_strategies,
            supportContacts: data.support_contacts
        });

        // Auto-scroll to bottom
        setTimeout(() => this.scrollToBottom(), 100);
    }

    addMessage(content, sender, metadata = {}) {
        const chatMessages = document.getElementById('chatMessages');
        if (!chatMessages) return;

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.innerHTML = sender === 'user' ? 
            '<i class="fas fa-user"></i>' : 
            '<i class="fas fa-robot"></i>';

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        // Add main message content
        const messageText = document.createElement('p');
        messageText.innerHTML = this.formatMessage(content);
        contentDiv.appendChild(messageText);

        // Add recommendations if present
        if (metadata.recommendations && metadata.recommendations.length > 0) {
            this.addRecommendationsToMessage(contentDiv, metadata.recommendations);
        }

        // Add coping strategies if present
        if (metadata.copingStrategies && metadata.copingStrategies.length > 0) {
            this.addCopingStrategiesToMessage(contentDiv, metadata.copingStrategies);
        }

        // Add support contacts if present
        if (metadata.supportContacts && metadata.supportContacts.length > 0) {
            this.addSupportContactsToMessage(contentDiv, metadata.supportContacts);
        }

        // Add emergency contacts for errors
        if (metadata.emergencyContacts && metadata.emergencyContacts.length > 0) {
            this.addEmergencyContactsToMessage(contentDiv, metadata.emergencyContacts);
        }

        // Add timestamp
        const timeSpan = document.createElement('span');
        timeSpan.className = 'message-time';
        timeSpan.textContent = new Date().toLocaleTimeString([], { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
        contentDiv.appendChild(timeSpan);

        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);

        // Store in message history
        this.messageHistory.push({
            content,
            sender,
            timestamp: new Date(),
            metadata
        });

        this.scrollToBottom();
    }

    addRecommendationsToMessage(contentDiv, recommendations) {
        const resourcesDiv = document.createElement('div');
        resourcesDiv.className = 'message-resources';

        const title = document.createElement('h4');
        title.textContent = '📚 Recommended Resources';
        resourcesDiv.appendChild(title);

        recommendations.forEach(resource => {
            const resourceItem = document.createElement('div');
            resourceItem.className = 'resource-item';

            const resourceTitle = document.createElement('div');
            resourceTitle.className = 'resource-title';
            resourceTitle.textContent = resource.title;

            const resourceDesc = document.createElement('div');
            resourceDesc.className = 'resource-description';
            resourceDesc.textContent = resource.description;

            resourceItem.appendChild(resourceTitle);
            resourceItem.appendChild(resourceDesc);

            if (resource.url) {
                const link = document.createElement('a');
                link.href = resource.url;
                link.target = '_blank';
                link.rel = 'noopener noreferrer';
                link.textContent = 'Learn More';
                link.style.fontSize = 'var(--font-size-xs)';
                link.style.color = 'var(--primary-color)';
                link.style.marginTop = 'var(--spacing-xs)';
                link.style.display = 'inline-block';
                resourceItem.appendChild(link);
            }

            resourcesDiv.appendChild(resourceItem);
        });

        contentDiv.appendChild(resourcesDiv);
    }

    addCopingStrategiesToMessage(contentDiv, strategies) {
        const strategiesDiv = document.createElement('div');
        strategiesDiv.className = 'message-resources';

        const title = document.createElement('h4');
        title.textContent = '🧘 Coping Strategies';
        strategiesDiv.appendChild(title);

        strategies.forEach(strategy => {
            const strategyItem = document.createElement('div');
            strategyItem.className = 'resource-item';
            strategyItem.style.borderLeftColor = 'var(--secondary-color)';

            const strategyText = document.createElement('div');
            strategyText.className = 'resource-title';
            strategyText.textContent = strategy;

            strategyItem.appendChild(strategyText);
            strategiesDiv.appendChild(strategyItem);
        });

        contentDiv.appendChild(strategiesDiv);
    }

    addSupportContactsToMessage(contentDiv, contacts) {
        const contactsDiv = document.createElement('div');
        contactsDiv.className = 'message-resources';

        const title = document.createElement('h4');
        title.textContent = '📞 Support Contacts';
        contactsDiv.appendChild(title);

        contacts.forEach(contact => {
            const contactItem = document.createElement('div');
            contactItem.className = 'resource-item';
            contactItem.style.borderLeftColor = 'var(--warning-color)';

            const contactTitle = document.createElement('div');
            contactTitle.className = 'resource-title';
            contactTitle.textContent = contact.name;

            const contactNumber = document.createElement('div');
            contactNumber.className = 'resource-description';
            contactNumber.innerHTML = `<strong>Phone:</strong> <a href="tel:${contact.number}">${contact.number}</a>`;

            contactItem.appendChild(contactTitle);
            contactItem.appendChild(contactNumber);
            contactsDiv.appendChild(contactItem);
        });

        contentDiv.appendChild(contactsDiv);
    }

    addEmergencyContactsToMessage(contentDiv, contacts) {
        const contactsDiv = document.createElement('div');
        contactsDiv.className = 'message-resources';
        contactsDiv.style.background = '#fef2f2';
        contactsDiv.style.border = '1px solid #fecaca';
        contactsDiv.style.borderRadius = 'var(--radius-md)';

        const title = document.createElement('h4');
        title.textContent = '🚨 Emergency Contacts';
        title.style.color = 'var(--error-color)';
        contactsDiv.appendChild(title);

        contacts.forEach(contact => {
            const contactItem = document.createElement('div');
            contactItem.className = 'resource-item';
            contactItem.style.borderLeftColor = 'var(--error-color)';
            contactItem.style.background = 'white';

            const contactTitle = document.createElement('div');
            contactTitle.className = 'resource-title';
            contactTitle.textContent = contact.name;

            const contactNumber = document.createElement('div');
            contactNumber.className = 'resource-description';
            contactNumber.innerHTML = `<strong>Phone:</strong> <a href="tel:${contact.number}" style="color: var(--error-color); font-weight: 600;">${contact.number}</a>`;

            contactItem.appendChild(contactTitle);
            contactItem.appendChild(contactNumber);
            contactsDiv.appendChild(contactItem);
        });

        contentDiv.appendChild(contactsDiv);
    }

    formatMessage(message) {
        // Convert line breaks to HTML
        message = message.replace(/\n/g, '<br>');
        
        // Make phone numbers clickable
        message = message.replace(/(\d{3,4}-\d{3,4}-\d{3,4}|\d{10,})/g, '<a href="tel:$1">$1</a>');
        
        // Make URLs clickable
        message = message.replace(/(https?:\/\/[^\s<>]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
        
        return message;
    }

    showTypingIndicator() {
        this.isTyping = true;
        this.updateSendButton();
        
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.style.display = 'flex';
        }
    }

    hideTypingIndicator() {
        this.isTyping = false;
        this.updateSendButton();
        
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.style.display = 'none';
        }
    }

    scrollToBottom() {
        const chatMessages = document.getElementById('chatMessages');
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }

    showCrisisModal(data) {
        const modal = document.getElementById('crisisModal');
        const content = document.getElementById('crisisContent');
        
        if (modal && content) {
            content.innerHTML = `
                <div style="color: var(--error-color); margin-bottom: var(--spacing-md);">
                    <p><strong>I'm very concerned about your safety right now.</strong></p>
                    <p>Please consider reaching out for immediate help:</p>
                </div>
                <div class="emergency-contacts" style="flex-direction: column; gap: var(--spacing-sm);">
                    ${data.emergency_contacts ? data.emergency_contacts.map(contact => 
                        `<a href="tel:${contact.number}" style="background: var(--error-color); color: white; padding: var(--spacing-sm) var(--spacing-md); border-radius: var(--radius-md); text-decoration: none; font-weight: 600;">
                            📞 ${contact.name}: ${contact.number}
                        </a>`
                    ).join('') : ''}
                </div>
                <p style="margin-top: var(--spacing-md); font-style: italic; color: var(--gray-600);">
                    Your life has value. Help is available. You are not alone.
                </p>
            `;
            
            this.showModal('crisisModal');
            
            // Auto-hide after 10 seconds if user doesn't interact
            setTimeout(() => {
                if (modal.classList.contains('active')) {
                    this.closeModal('crisisModal');
                }
            }, 10000);
        }
    }

    showModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
        }
    }

    closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    }

    async showResources() {
        const modal = document.getElementById('resourcesModal');
        if (!modal) return;

        this.showModal('resourcesModal');

        // Load resources
        try {
            const response = await fetch('/api/resources');
            const data = await response.json();
            
            this.populateResourceModal(data.resources);
        } catch (error) {
            console.error('Error loading resources:', error);
            const resourceLists = document.querySelectorAll('.resource-list');
            resourceLists.forEach(list => {
                list.innerHTML = '<div class="loading">Unable to load resources</div>';
            });
        }
    }

    populateResourceModal(resources) {
        const crisisResources = document.getElementById('crisisResources');
        const selfHelpResources = document.getElementById('selfHelpResources');

        if (crisisResources && selfHelpResources) {
            // Filter resources by type
            const crisis = resources.filter(r => r.type === 'crisis_resource');
            const selfHelp = resources.filter(r => r.type === 'self_help_tool');

            // Populate crisis resources
            crisisResources.innerHTML = crisis.length > 0 ? 
                crisis.map(resource => this.createResourceCard(resource)).join('') :
                '<div class="loading">No crisis resources available</div>';

            // Populate self-help resources
            selfHelpResources.innerHTML = selfHelp.length > 0 ? 
                selfHelp.map(resource => this.createResourceCard(resource)).join('') :
                '<div class="loading">No self-help resources available</div>';
        }
    }

    createResourceCard(resource) {
        return `
            <div class="resource-card">
                <h5>${resource.title}</h5>
                <p>${resource.description}</p>
                <div class="resource-meta">
                    <span>⏱️ ${resource.estimated_time}</span>
                    <span>💰 ${resource.accessibility}</span>
                    ${resource.format ? `<span>📱 ${resource.format}</span>` : ''}
                </div>
                ${resource.url ? `<a href="${resource.url}" target="_blank" rel="noopener noreferrer" style="color: var(--primary-color); font-size: var(--font-size-sm); margin-top: var(--spacing-sm); display: inline-block;">Learn More →</a>` : ''}
                ${resource.contact_info ? `<div style="margin-top: var(--spacing-sm); font-weight: 600; color: var(--error-color);">📞 ${resource.contact_info}</div>` : ''}
            </div>
        `;
    }

    newConversation() {
        if (confirm('Start a new conversation? This will clear your current chat history for privacy.')) {
            // Clear chat messages except the initial AI greeting
            const chatMessages = document.getElementById('chatMessages');
            if (chatMessages) {
                chatMessages.innerHTML = `
                    <div class="message ai-message">
                        <div class="message-avatar">
                            <i class="fas fa-robot"></i>
                        </div>
                        <div class="message-content">
                            <p>Hello! I'm MindMitra, your confidential mental wellness companion. I'm here to listen, support, and help you navigate any challenges you're facing.</p>
                            <p>This conversation is completely anonymous and private. Feel free to share whatever is on your mind - whether it's stress, anxiety, family pressure, studies, relationships, or anything else.</p>
                            <p>How are you feeling today? 💙</p>
                            <span class="message-time">Just now</span>
                        </div>
                    </div>
                `;
            }

            // Reset session
            this.sessionId = null;
            this.messageHistory = [];

            // Clear input
            const messageInput = document.getElementById('messageInput');
            if (messageInput) {
                messageInput.value = '';
                this.adjustTextareaHeight();
            }

            // Clean up server session
            fetch('/api/session/cleanup', { 
                method: 'POST',
                credentials: 'same-origin'
            }).catch(console.error);
        }
    }

    sendQuickMessage(message) {
        const messageInput = document.getElementById('messageInput');
        if (messageInput && !this.isTyping) {
            messageInput.value = message;
            this.sendMessage();
        }
    }
}

// Global functions for HTML onclick handlers
function startChat() {
    const welcomeSection = document.getElementById('welcomeSection');
    const chatInterface = document.getElementById('chatInterface');
    
    if (welcomeSection && chatInterface) {
        welcomeSection.style.display = 'none';
        chatInterface.style.display = 'flex';
        
        // Focus on message input
        const messageInput = document.getElementById('messageInput');
        if (messageInput) {
            setTimeout(() => messageInput.focus(), 100);
        }
    }
}

function sendMessage() {
    if (window.chatApp) {
        window.chatApp.sendMessage();
    }
}

function sendQuickMessage(message) {
    if (window.chatApp) {
        window.chatApp.sendQuickMessage(message);
    }
}

function showResources() {
    if (window.chatApp) {
        window.chatApp.showResources();
    }
}

function newConversation() {
    if (window.chatApp) {
        window.chatApp.newConversation();
    }
}

function closeModal(modalId) {
    if (window.chatApp) {
        window.chatApp.closeModal(modalId);
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.chatApp = new MentalWellnessChat();
    
    // Close modals when clicking outside
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            const modalId = e.target.id;
            if (modalId) {
                closeModal(modalId);
            }
        }
    });

    // Handle escape key to close modals
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const activeModal = document.querySelector('.modal.active');
            if (activeModal) {
                closeModal(activeModal.id);
            }
        }
    });
});
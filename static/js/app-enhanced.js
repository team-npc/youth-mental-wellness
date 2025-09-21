// Enhanced Mental Wellness AI - Frontend JavaScript with Authentication
import authService from './auth.js';
import { initializeChatService, getChatService } from './chat-service.js';

class EnhancedMentalWellnessApp {
    constructor() {
        this.authService = authService;
        this.chatService = null;
        this.currentUser = null;
        this.isAuthenticated = false;
        this.currentView = 'welcome'; // welcome, chat, history, profile
        
        this.init();
    }
    
    async init() {
        // Initialize chat service
        this.chatService = initializeChatService(this.authService);
        
        // Setup authentication listeners
        this.setupAuthListeners();
        
        // Setup event listeners
        this.setupEventListeners();
        
        // Setup chat listeners
        this.setupChatListeners();
        
        // Initialize UI
        this.initializeUI();
        
        console.log('MindMitra Enhanced App initialized');
    }
    
    // ================================
    // AUTHENTICATION SETUP
    // ================================
    
    setupAuthListeners() {
        this.authService.addAuthStateListener((user) => {
            this.currentUser = user;
            this.isAuthenticated = !!user;
            this.updateUIForAuthState();
            
            if (user) {
                console.log('User authenticated:', user.email);
                this.loadUserData();
            } else {
                console.log('User signed out');
                this.clearUserData();
            }
        });
    }
    
    async updateUIForAuthState() {
        const authButtons = document.querySelector('.auth-buttons');
        const userProfile = document.querySelector('.user-profile');
        const chatHistory = document.querySelector('.chat-history-panel');
        const anonymousNotice = document.querySelector('.anonymous-notice');
        
        if (this.isAuthenticated) {
            // Show authenticated UI
            if (authButtons) authButtons.style.display = 'none';
            if (userProfile) {
                userProfile.style.display = 'flex';
                this.updateUserProfileUI();
            }
            if (chatHistory) chatHistory.style.display = 'block';
            if (anonymousNotice) anonymousNotice.style.display = 'none';
            
            // Load chat history
            await this.loadChatHistory();
            
        } else {
            // Show anonymous UI
            if (authButtons) authButtons.style.display = 'flex';
            if (userProfile) userProfile.style.display = 'none';
            if (chatHistory) chatHistory.style.display = 'none';
            if (anonymousNotice) anonymousNotice.style.display = 'block';
        }
    }
    
    updateUserProfileUI() {
        if (!this.currentUser) return;
        
        const userAvatar = document.querySelector('.user-avatar img');
        const userName = document.querySelector('.user-name');
        const userEmail = document.querySelector('.user-email');
        
        if (userAvatar) {
            userAvatar.src = this.currentUser.photoURL || '/static/images/default-avatar.png';
            userAvatar.alt = this.currentUser.displayName || 'User';
        }
        
        if (userName) {
            userName.textContent = this.currentUser.displayName || 'User';
        }
        
        if (userEmail) {
            userEmail.textContent = this.currentUser.email;
        }
    }
    
    // ================================
    // EVENT LISTENERS
    // ================================
    
    setupEventListeners() {
        // Authentication buttons
        this.setupAuthButtons();
        
        // Chat interface
        this.setupChatInterface();
        
        // Navigation
        this.setupNavigation();
        
        // Profile management
        this.setupProfileManagement();
        
        // Chat history
        this.setupChatHistory();
    }
    
    setupAuthButtons() {
        // Google Sign In
        const googleSignInBtn = document.getElementById('googleSignIn');
        if (googleSignInBtn) {
            googleSignInBtn.addEventListener('click', async () => {
                try {
                    this.showLoading(googleSignInBtn, 'Signing in...');
                    const result = await this.authService.signInWithGoogle();
                    if (!result.success) {
                        this.showError('Google sign-in failed: ' + result.error);
                    }
                } catch (error) {
                    this.showError('Sign-in error: ' + error.message);
                } finally {
                    this.hideLoading(googleSignInBtn, 'Sign in with Google');
                }
            });
        }
        
        // Email Sign In
        const emailSignInForm = document.getElementById('emailSignInForm');
        if (emailSignInForm) {
            emailSignInForm.addEventListener('submit', async (e) => {\n                e.preventDefault();\n                const formData = new FormData(e.target);\n                const email = formData.get('email');\n                const password = formData.get('password');\n                \n                try {\n                    this.showFormLoading(e.target);\n                    const result = await this.authService.signInWithEmail(email, password);\n                    if (!result.success) {\n                        this.showError('Sign-in failed: ' + result.error);\n                    }\n                } catch (error) {\n                    this.showError('Sign-in error: ' + error.message);\n                } finally {\n                    this.hideFormLoading(e.target);\n                }\n            });\n        }\n        \n        // Email Sign Up\n        const emailSignUpForm = document.getElementById('emailSignUpForm');\n        if (emailSignUpForm) {\n            emailSignUpForm.addEventListener('submit', async (e) => {\n                e.preventDefault();\n                const formData = new FormData(e.target);\n                const email = formData.get('email');\n                const password = formData.get('password');\n                const confirmPassword = formData.get('confirmPassword');\n                const displayName = formData.get('displayName');\n                \n                if (password !== confirmPassword) {\n                    this.showError('Passwords do not match');\n                    return;\n                }\n                \n                try {\n                    this.showFormLoading(e.target);\n                    const result = await this.authService.signUpWithEmail(email, password, displayName);\n                    if (!result.success) {\n                        this.showError('Sign-up failed: ' + result.error);\n                    } else {\n                        this.showSuccess('Account created successfully!');\n                    }\n                } catch (error) {\n                    this.showError('Sign-up error: ' + error.message);\n                } finally {\n                    this.hideFormLoading(e.target);\n                }\n            });\n        }\n        \n        // Sign Out\n        const signOutBtn = document.getElementById('signOut');\n        if (signOutBtn) {\n            signOutBtn.addEventListener('click', async () => {\n                try {\n                    await this.authService.signOut();\n                    this.showSuccess('Signed out successfully');\n                } catch (error) {\n                    this.showError('Sign-out error: ' + error.message);\n                }\n            });\n        }\n    }\n    \n    setupChatInterface() {\n        // Message input\n        const messageInput = document.getElementById('messageInput');\n        const sendButton = document.getElementById('sendButton');\n        \n        if (messageInput) {\n            messageInput.addEventListener('keydown', (e) => {\n                if (e.key === 'Enter' && !e.shiftKey) {\n                    e.preventDefault();\n                    this.sendMessage();\n                } else if (e.key === 'Enter' && e.shiftKey) {\n                    return; // Allow new line\n                }\n            });\n            \n            messageInput.addEventListener('input', () => {\n                this.adjustTextareaHeight();\n                this.updateSendButton();\n            });\n        }\n        \n        if (sendButton) {\n            sendButton.addEventListener('click', () => this.sendMessage());\n        }\n        \n        // Start chat button\n        const startChatBtn = document.querySelector('.start-chat-btn');\n        if (startChatBtn) {\n            startChatBtn.addEventListener('click', () => this.startChat());\n        }\n        \n        // New conversation button\n        const newConversationBtn = document.getElementById('newConversation');\n        if (newConversationBtn) {\n            newConversationBtn.addEventListener('click', () => this.startNewConversation());\n        }\n        \n        // Quick action buttons\n        document.querySelectorAll('.quick-action').forEach(btn => {\n            btn.addEventListener('click', (e) => {\n                const message = e.target.textContent;\n                this.sendQuickMessage(message);\n            });\n        });\n    }\n    \n    setupNavigation() {\n        // Navigation links\n        document.querySelectorAll('.nav-link').forEach(link => {\n            link.addEventListener('click', (e) => {\n                e.preventDefault();\n                const view = e.target.getAttribute('data-view') || 'chat';\n                this.switchView(view);\n            });\n        });\n    }\n    \n    setupProfileManagement() {\n        // Profile form\n        const profileForm = document.getElementById('profileForm');\n        if (profileForm) {\n            profileForm.addEventListener('submit', async (e) => {\n                e.preventDefault();\n                await this.updateUserProfile(new FormData(e.target));\n            });\n        }\n    }\n    \n    setupChatHistory() {\n        // Search chat history\n        const historySearch = document.getElementById('historySearch');\n        if (historySearch) {\n            let searchTimeout;\n            historySearch.addEventListener('input', (e) => {\n                clearTimeout(searchTimeout);\n                searchTimeout = setTimeout(() => {\n                    this.searchChatHistory(e.target.value);\n                }, 300);\n            });\n        }\n        \n        // Delete session buttons (delegated)\n        document.addEventListener('click', (e) => {\n            if (e.target.matches('.delete-session-btn')) {\n                const sessionId = e.target.getAttribute('data-session-id');\n                this.deleteSession(sessionId);\n            }\n        });\n    }\n    \n    // ================================\n    // CHAT LISTENERS\n    // ================================\n    \n    setupChatListeners() {\n        // Message received\n        this.chatService.addMessageListener((messageData) => {\n            this.handleNewMessage(messageData);\n        });\n        \n        // Session updated\n        this.chatService.addSessionListener((session) => {\n            this.handleSessionUpdate(session);\n        });\n        \n        // History updated\n        this.chatService.addHistoryListener((history) => {\n            this.updateChatHistoryUI(history);\n        });\n        \n        // Typing indicator\n        document.addEventListener('chatTypingChanged', (e) => {\n            this.updateTypingIndicator(e.detail.isTyping);\n        });\n    }\n    \n    // ================================\n    // UI INITIALIZATION\n    // ================================\n    \n    initializeUI() {\n        // Adjust textarea height\n        this.adjustTextareaHeight();\n        \n        // Initialize tooltips\n        this.initializeTooltips();\n        \n        // Setup modal handlers\n        this.setupModals();\n        \n        // Setup theme\n        this.initializeTheme();\n    }\n    \n    // ================================\n    // CHAT FUNCTIONALITY\n    // ================================\n    \n    startChat() {\n        this.switchView('chat');\n        document.getElementById('welcomeSection').style.display = 'none';\n        document.getElementById('chatInterface').style.display = 'block';\n        \n        // Focus on input\n        const messageInput = document.getElementById('messageInput');\n        if (messageInput) {\n            messageInput.focus();\n        }\n    }\n    \n    async startNewConversation() {\n        try {\n            if (this.isAuthenticated) {\n                await this.chatService.createNewSession();\n            }\n            \n            // Clear current chat display\n            const chatMessages = document.getElementById('chatMessages');\n            if (chatMessages) {\n                // Keep the initial AI greeting\n                const initialMessage = chatMessages.querySelector('.ai-message');\n                chatMessages.innerHTML = '';\n                if (initialMessage) {\n                    chatMessages.appendChild(initialMessage.cloneNode(true));\n                }\n            }\n            \n            this.showSuccess('New conversation started');\n            \n        } catch (error) {\n            console.error('Error starting new conversation:', error);\n            this.showError('Failed to start new conversation');\n        }\n    }\n    \n    async sendMessage() {\n        const messageInput = document.getElementById('messageInput');\n        const content = messageInput.value.trim();\n        \n        if (!content) return;\n        \n        try {\n            // Clear input\n            messageInput.value = '';\n            this.adjustTextareaHeight();\n            this.updateSendButton();\n            \n            // Add user message to UI immediately\n            this.addMessageToUI({\n                role: 'user',\n                content: content,\n                created_at: new Date().toISOString()\n            });\n            \n            // Send message through chat service\n            await this.chatService.sendMessage(content);\n            \n        } catch (error) {\n            console.error('Error sending message:', error);\n            this.showError(error.message || 'Failed to send message');\n        }\n    }\n    \n    sendQuickMessage(message) {\n        const messageInput = document.getElementById('messageInput');\n        if (messageInput) {\n            messageInput.value = message;\n            this.sendMessage();\n        }\n    }\n    \n    handleNewMessage(messageData) {\n        // Add AI response to UI\n        if (messageData.aiMessage) {\n            this.addMessageToUI(messageData.aiMessage);\n        }\n        \n        // Handle crisis intervention\n        if (messageData.crisisIntervention) {\n            this.showCrisisIntervention(messageData.crisisIntervention);\n        }\n        \n        // Show recommended resources\n        if (messageData.recommendedResources && messageData.recommendedResources.length > 0) {\n            this.showRecommendedResources(messageData.recommendedResources);\n        }\n        \n        // Update chat history if authenticated\n        if (this.isAuthenticated) {\n            this.loadChatHistory();\n        }\n    }\n    \n    handleSessionUpdate(session) {\n        // Update UI with session info\n        console.log('Session updated:', session);\n    }\n    \n    // ================================\n    // UI HELPERS\n    // ================================\n    \n    addMessageToUI(message) {\n        const chatMessages = document.getElementById('chatMessages');\n        if (!chatMessages) return;\n        \n        const messageElement = document.createElement('div');\n        messageElement.className = `message ${message.role}-message`;\n        \n        messageElement.innerHTML = `\n            <div class=\"message-avatar\">\n                <i class=\"fas fa-${message.role === 'user' ? 'user' : 'robot'}\"></i>\n            </div>\n            <div class=\"message-content\">\n                <p>${this.formatMessageContent(message.content)}</p>\n                <span class=\"message-time\">${this.formatTime(message.created_at)}</span>\n            </div>\n        `;\n        \n        chatMessages.appendChild(messageElement);\n        this.scrollToBottom();\n    }\n    \n    formatMessageContent(content) {\n        // Basic formatting for message content\n        return content\n            .replace(/\\n/g, '<br>')\n            .replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>')\n            .replace(/\\*(.*?)\\*/g, '<em>$1</em>');\n    }\n    \n    formatTime(timestamp) {\n        if (!timestamp) return 'Just now';\n        \n        const date = new Date(timestamp);\n        const now = new Date();\n        const diff = now - date;\n        \n        if (diff < 60000) return 'Just now';\n        if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;\n        if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;\n        \n        return date.toLocaleDateString();\n    }\n    \n    updateTypingIndicator(isTyping) {\n        const typingIndicator = document.getElementById('typingIndicator');\n        if (typingIndicator) {\n            typingIndicator.style.display = isTyping ? 'flex' : 'none';\n        }\n        \n        if (isTyping) {\n            this.scrollToBottom();\n        }\n    }\n    \n    adjustTextareaHeight() {\n        const messageInput = document.getElementById('messageInput');\n        if (messageInput) {\n            messageInput.style.height = 'auto';\n            messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';\n        }\n    }\n    \n    updateSendButton() {\n        const messageInput = document.getElementById('messageInput');\n        const sendButton = document.getElementById('sendButton');\n        \n        if (messageInput && sendButton) {\n            const hasContent = messageInput.value.trim().length > 0;\n            sendButton.disabled = !hasContent;\n        }\n    }\n    \n    scrollToBottom() {\n        const chatMessages = document.getElementById('chatMessages');\n        if (chatMessages) {\n            chatMessages.scrollTo({\n                top: chatMessages.scrollHeight,\n                behavior: 'smooth'\n            });\n        }\n    }\n    \n    // ================================\n    // USER DATA MANAGEMENT\n    // ================================\n    \n    async loadUserData() {\n        try {\n            const userData = this.authService.getStoredUser();\n            if (userData) {\n                console.log('Loaded user data:', userData);\n            }\n        } catch (error) {\n            console.error('Error loading user data:', error);\n        }\n    }\n    \n    clearUserData() {\n        this.chatService.clearData();\n        this.updateChatHistoryUI([]);\n    }\n    \n    async loadChatHistory() {\n        try {\n            await this.chatService.getChatHistory();\n        } catch (error) {\n            console.error('Error loading chat history:', error);\n        }\n    }\n    \n    updateChatHistoryUI(history) {\n        const historyContainer = document.getElementById('chatHistoryList');\n        if (!historyContainer) return;\n        \n        if (history.length === 0) {\n            historyContainer.innerHTML = '<p class=\"no-history\">No chat history yet</p>';\n            return;\n        }\n        \n        historyContainer.innerHTML = history.map(session => `\n            <div class=\"history-item\" data-session-id=\"${session.id}\">\n                <div class=\"history-header\">\n                    <h4>${session.title}</h4>\n                    <button class=\"delete-session-btn\" data-session-id=\"${session.id}\">\n                        <i class=\"fas fa-trash\"></i>\n                    </button>\n                </div>\n                <p class=\"history-meta\">${session.message_count} messages • ${this.formatTime(session.last_message_at)}</p>\n                <div class=\"history-emotions\">\n                    ${session.dominant_emotions.map(emotion => `<span class=\"emotion-tag\">${emotion}</span>`).join('')}\n                </div>\n            </div>\n        `).join('');\n        \n        // Add click handlers for history items\n        historyContainer.querySelectorAll('.history-item').forEach(item => {\n            item.addEventListener('click', (e) => {\n                if (!e.target.matches('.delete-session-btn')) {\n                    const sessionId = item.getAttribute('data-session-id');\n                    this.loadSession(sessionId);\n                }\n            });\n        });\n    }\n    \n    async loadSession(sessionId) {\n        try {\n            const session = await this.chatService.loadSession(sessionId);\n            \n            // Update chat UI with session messages\n            const chatMessages = document.getElementById('chatMessages');\n            if (chatMessages && session.messages) {\n                chatMessages.innerHTML = '';\n                session.messages.forEach(message => {\n                    this.addMessageToUI(message);\n                });\n            }\n            \n            this.switchView('chat');\n            \n        } catch (error) {\n            console.error('Error loading session:', error);\n            this.showError('Failed to load conversation');\n        }\n    }\n    \n    async deleteSession(sessionId) {\n        if (!confirm('Are you sure you want to delete this conversation?')) {\n            return;\n        }\n        \n        try {\n            await this.chatService.deleteSession(sessionId);\n            this.showSuccess('Conversation deleted');\n        } catch (error) {\n            console.error('Error deleting session:', error);\n            this.showError('Failed to delete conversation');\n        }\n    }\n    \n    async searchChatHistory(query) {\n        if (!query.trim()) {\n            await this.loadChatHistory();\n            return;\n        }\n        \n        try {\n            const results = await this.chatService.searchChatHistory(query);\n            // Update UI with search results\n            console.log('Search results:', results);\n        } catch (error) {\n            console.error('Error searching chat history:', error);\n        }\n    }\n    \n    // ================================\n    // VIEW MANAGEMENT\n    // ================================\n    \n    switchView(viewName) {\n        this.currentView = viewName;\n        \n        // Update navigation\n        document.querySelectorAll('.nav-link').forEach(link => {\n            link.classList.remove('active');\n            if (link.getAttribute('data-view') === viewName) {\n                link.classList.add('active');\n            }\n        });\n        \n        // Show/hide sections\n        document.querySelectorAll('.view-section').forEach(section => {\n            section.style.display = 'none';\n        });\n        \n        const targetSection = document.getElementById(`${viewName}View`);\n        if (targetSection) {\n            targetSection.style.display = 'block';\n        }\n    }\n    \n    // ================================\n    // UTILITY METHODS\n    // ================================\n    \n    showLoading(button, text) {\n        if (button) {\n            button.disabled = true;\n            button.innerHTML = `<i class=\"fas fa-spinner fa-spin\"></i> ${text}`;\n        }\n    }\n    \n    hideLoading(button, originalText) {\n        if (button) {\n            button.disabled = false;\n            button.innerHTML = originalText;\n        }\n    }\n    \n    showFormLoading(form) {\n        const submitBtn = form.querySelector('button[type=\"submit\"]');\n        if (submitBtn) {\n            submitBtn.disabled = true;\n            submitBtn.innerHTML = '<i class=\"fas fa-spinner fa-spin\"></i> Processing...';\n        }\n    }\n    \n    hideFormLoading(form) {\n        const submitBtn = form.querySelector('button[type=\"submit\"]');\n        if (submitBtn) {\n            submitBtn.disabled = false;\n            const originalText = submitBtn.getAttribute('data-original-text') || 'Submit';\n            submitBtn.innerHTML = originalText;\n        }\n    }\n    \n    showError(message) {\n        this.showNotification(message, 'error');\n    }\n    \n    showSuccess(message) {\n        this.showNotification(message, 'success');\n    }\n    \n    showNotification(message, type = 'info') {\n        // Create notification element\n        const notification = document.createElement('div');\n        notification.className = `notification notification-${type}`;\n        notification.innerHTML = `\n            <div class=\"notification-content\">\n                <i class=\"fas fa-${type === 'error' ? 'exclamation-circle' : type === 'success' ? 'check-circle' : 'info-circle'}\"></i>\n                <span>${message}</span>\n            </div>\n            <button class=\"notification-close\">\n                <i class=\"fas fa-times\"></i>\n            </button>\n        `;\n        \n        // Add to page\n        document.body.appendChild(notification);\n        \n        // Auto remove after 5 seconds\n        setTimeout(() => {\n            if (notification.parentNode) {\n                notification.remove();\n            }\n        }, 5000);\n        \n        // Manual close handler\n        notification.querySelector('.notification-close').addEventListener('click', () => {\n            notification.remove();\n        });\n    }\n    \n    showCrisisIntervention(crisisData) {\n        const modal = document.getElementById('crisisModal');\n        if (modal) {\n            const content = modal.querySelector('#crisisContent');\n            if (content) {\n                content.innerHTML = `\n                    <div class=\"crisis-alert\">\n                        <h4>🚨 We're concerned about you</h4>\n                        <p>${crisisData.message}</p>\n                        <div class=\"crisis-resources\">\n                            ${crisisData.resources.map(resource => `<p><strong>${resource.title}:</strong> ${resource.description}</p>`).join('')}\n                        </div>\n                    </div>\n                `;\n            }\n            this.showModal('crisisModal');\n        }\n    }\n    \n    showRecommendedResources(resources) {\n        // Add resources to the current message or show in a separate section\n        console.log('Recommended resources:', resources);\n    }\n    \n    // Modal management\n    setupModals() {\n        document.querySelectorAll('.modal').forEach(modal => {\n            modal.addEventListener('click', (e) => {\n                if (e.target === modal) {\n                    this.closeModal(modal.id);\n                }\n            });\n        });\n        \n        document.querySelectorAll('.close-btn').forEach(btn => {\n            btn.addEventListener('click', (e) => {\n                const modal = e.target.closest('.modal');\n                if (modal) {\n                    this.closeModal(modal.id);\n                }\n            });\n        });\n    }\n    \n    showModal(modalId) {\n        const modal = document.getElementById(modalId);\n        if (modal) {\n            modal.classList.add('active');\n        }\n    }\n    \n    closeModal(modalId) {\n        const modal = document.getElementById(modalId);\n        if (modal) {\n            modal.classList.remove('active');\n        }\n    }\n    \n    initializeTooltips() {\n        // Initialize tooltip functionality\n        document.querySelectorAll('[data-tooltip]').forEach(element => {\n            element.addEventListener('mouseenter', (e) => {\n                this.showTooltip(e.target, e.target.getAttribute('data-tooltip'));\n            });\n            \n            element.addEventListener('mouseleave', () => {\n                this.hideTooltip();\n            });\n        });\n    }\n    \n    showTooltip(element, text) {\n        // Tooltip implementation\n        console.log('Show tooltip:', text);\n    }\n    \n    hideTooltip() {\n        // Hide tooltip implementation\n    }\n    \n    initializeTheme() {\n        // Theme initialization\n        const savedTheme = localStorage.getItem('mindmitra_theme') || 'light';\n        document.body.classList.add(`theme-${savedTheme}`);\n    }\n}\n\n// Initialize app when DOM is ready\nif (document.readyState === 'loading') {\n    document.addEventListener('DOMContentLoaded', () => {\n        window.mindMitraApp = new EnhancedMentalWellnessApp();\n    });\n} else {\n    window.mindMitraApp = new EnhancedMentalWellnessApp();\n}\n\n// Export for potential external use\nexport default EnhancedMentalWellnessApp;
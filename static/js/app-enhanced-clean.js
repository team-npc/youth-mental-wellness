// Enhanced Mental Wellness AI - Main Frontend Application
import authService from './auth.js';
import { initializeChatService, getChatService } from './chat-service.js';

class EnhancedMentalWellnessApp {
    constructor() {
        this.authService = authService;
        this.chatService = null;
        this.currentUser = null;
        this.isAuthenticated = false;
        this.currentView = 'welcome';
        
        this.init();
    }
    
    async init() {
        try {
            // Wait for DOM to be ready
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', () => this.initializeApp());
            } else {
                this.initializeApp();
            }
        } catch (error) {
            console.error('Failed to initialize app:', error);
        }
    }
    
    async initializeApp() {
        try {
            console.log('Starting app initialization...');
            
            // Wait for auth service to be ready
            console.log('Waiting for auth service...');
            await this.waitForAuthService();
            console.log('Auth service ready');
            
            // Initialize chat service
            console.log('Initializing chat service...');
            this.chatService = initializeChatService(this.authService);
            
            // Setup listeners
            console.log('Setting up listeners...');
            this.setupAuthListeners();
            this.setupEventListeners();
            this.setupChatListeners();
            this.initializeUI();
            
            console.log('MindMitra Enhanced App initialized successfully');
            
            // Make app globally available immediately
            window.app = this;
            
        } catch (error) {
            console.error('Error during app initialization:', error);
            console.error('Error details:', error.stack);
        }
    }
    
    async waitForAuthService() {
        let attempts = 0;
        const maxAttempts = 50; // 5 seconds
        
        while ((!this.authService || !this.authService.initialized) && attempts < maxAttempts) {
            await new Promise(resolve => setTimeout(resolve, 100));
            attempts++;
        }
        
        if (attempts >= maxAttempts) {
            console.warn('Auth service not ready, continuing anyway');
        }
    }
    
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
        const anonymousMode = document.getElementById('anonymousMode');
        const userMenu = document.getElementById('userMenu');
        const historyBtn = document.getElementById('historyBtn');
        
        if (this.isAuthenticated && this.currentUser) {
            // Show authenticated UI
            if (anonymousMode) anonymousMode.style.display = 'none';
            if (userMenu) {
                userMenu.style.display = 'flex';
                const userName = document.getElementById('userName');
                if (userName) {
                    userName.textContent = this.currentUser.displayName || this.currentUser.email || 'User';
                }
                
                const userAvatar = document.getElementById('userAvatar');
                const userAvatarPlaceholder = document.getElementById('userAvatarPlaceholder');
                if (this.currentUser.photoURL) {
                    if (userAvatar) {
                        userAvatar.src = this.currentUser.photoURL;
                        userAvatar.style.display = 'block';
                    }
                    if (userAvatarPlaceholder) userAvatarPlaceholder.style.display = 'none';
                } else {
                    if (userAvatar) userAvatar.style.display = 'none';
                    if (userAvatarPlaceholder) userAvatarPlaceholder.style.display = 'flex';
                }
            }
            if (historyBtn) historyBtn.style.display = 'block';
        } else {
            // Show anonymous UI
            if (anonymousMode) anonymousMode.style.display = 'flex';
            if (userMenu) userMenu.style.display = 'none';
            if (historyBtn) historyBtn.style.display = 'none';
        }
    }
    
    setupEventListeners() {
        // Message input handling
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        
        if (messageInput) {
            messageInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });
            
            messageInput.addEventListener('input', this.autoResizeTextarea);
        }
        
        if (sendButton) {
            sendButton.addEventListener('click', () => this.sendMessage());
        }
        
        // Setup auth form listeners
        this.setupAuthFormListeners();
    }
    
    setupAuthFormListeners() {
        // Sign in form
        const signinForm = document.getElementById('signinForm');
        if (signinForm) {
            signinForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const email = document.getElementById('signinEmail').value;
                const password = document.getElementById('signinPassword').value;
                await this.handleSignIn(email, password);
            });
        }
        
        // Sign up form
        const signupForm = document.getElementById('signupForm');
        if (signupForm) {
            signupForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const name = document.getElementById('signupName').value;
                const email = document.getElementById('signupEmail').value;
                const password = document.getElementById('signupPassword').value;
                const confirmPassword = document.getElementById('confirmPassword').value;
                
                if (password !== confirmPassword) {
                    this.showError('Passwords do not match');
                    return;
                }
                
                await this.handleSignUp(email, password, name);
            });
        }
    }
    
    setupChatListeners() {
        if (this.chatService) {
            this.chatService.onMessage = (message) => this.addMessageToUI(message);
            this.chatService.onError = (error) => this.showError(error);
            this.chatService.onTyping = (isTyping) => this.showTypingIndicator(isTyping);
        }
    }
    
    initializeUI() {
        // Setup modals
        this.setupModals();
        
        // Initialize chat interface state
        this.currentView = 'welcome';
        this.updateViewState();
    }
    
    setupModals() {
        // Close modal when clicking outside
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                this.closeModal(e.target.id);
            }
        });
        
        // Setup close buttons
        document.querySelectorAll('.close-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                if (modal) {
                    this.closeModal(modal.id);
                }
            });
        });
    }
    
    // Navigation functions
    showChatInterface(event) {
        if (event) {
            event.preventDefault();
        }
        
        const welcomeSection = document.getElementById('welcomeSection');
        const chatInterface = document.getElementById('chatInterface');
        
        if (welcomeSection) welcomeSection.style.display = 'none';
        if (chatInterface) chatInterface.style.display = 'block';
        
        this.currentView = 'chat';
        this.updateNavigation();
        
        // Focus on message input
        const messageInput = document.getElementById('messageInput');
        if (messageInput) {
            setTimeout(() => messageInput.focus(), 100);
        }
    }
    
    startChat() {
        this.showChatInterface();
    }
    
    updateNavigation() {
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        
        if (this.currentView === 'chat') {
            const chatLink = document.querySelector('a[onclick*="showChatInterface"]');
            if (chatLink) chatLink.classList.add('active');
        }
    }
    
    updateViewState() {
        const welcomeSection = document.getElementById('welcomeSection');
        const chatInterface = document.getElementById('chatInterface');
        
        if (this.currentView === 'welcome') {
            if (welcomeSection) welcomeSection.style.display = 'block';
            if (chatInterface) chatInterface.style.display = 'none';
        } else if (this.currentView === 'chat') {
            if (welcomeSection) welcomeSection.style.display = 'none';
            if (chatInterface) chatInterface.style.display = 'block';
        }
    }
    
    // Authentication functions
    async handleSignIn(email, password) {
        this.showLoading(true);
        try {
            const result = await this.authService.signInWithEmail(email, password);
            if (result.success) {
                this.closeModal('loginModal');
                this.showSuccess('Successfully signed in!');
            } else {
                this.showError(result.error);
            }
        } catch (error) {
            this.showError('Sign in failed: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }
    
    async handleSignUp(email, password, displayName) {
        this.showLoading(true);
        try {
            const result = await this.authService.signUpWithEmail(email, password, displayName);
            if (result.success) {
                this.closeModal('loginModal');
                this.showSuccess('Account created successfully!');
            } else {
                this.showError(result.error);
            }
        } catch (error) {
            this.showError('Sign up failed: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }
    
    async handleGoogleSignIn() {
        this.showLoading(true);
        try {
            const result = await this.authService.signInWithGoogle();
            if (result.success) {
                this.closeModal('loginModal');
                this.showSuccess('Successfully signed in with Google!');
            } else {
                this.showError(result.error);
            }
        } catch (error) {
            this.showError('Google sign in failed: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }
    
    async handleSignOut() {
        try {
            const result = await this.authService.signOut();
            if (result.success) {
                this.showSuccess('Successfully signed out');
                this.closeUserDropdown();
            } else {
                this.showError('Sign out failed');
            }
        } catch (error) {
            this.showError('Sign out failed: ' + error.message);
        }
    }
    
    // Modal functions
    showLoginModal() {
        const modal = document.getElementById('loginModal');
        if (modal) {
            modal.style.display = 'flex';
            // Clear forms
            this.clearForms();
        }
    }
    
    closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.style.display = 'none';
        }
    }
    
    switchAuthTab(tab) {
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
        
        this.clearForms();
    }
    
    clearForms() {
        document.querySelectorAll('.auth-form input').forEach(input => {
            input.value = '';
        });
    }
    
    continueAnonymously() {
        this.closeModal('loginModal');
        this.showChatInterface();
    }
    
    // User dropdown functions
    toggleUserDropdown() {
        const dropdown = document.getElementById('userDropdown');
        if (dropdown) {
            dropdown.classList.toggle('show');
        }
    }
    
    closeUserDropdown() {
        const dropdown = document.getElementById('userDropdown');
        if (dropdown) {
            dropdown.classList.remove('show');
        }
    }
    
    // Chat functions
    async sendMessage() {
        const messageInput = document.getElementById('messageInput');
        if (!messageInput) return;
        
        const message = messageInput.value.trim();
        if (!message) return;
        
        // Clear input and add user message
        messageInput.value = '';
        this.addMessageToUI({
            role: 'user',
            content: message,
            timestamp: new Date()
        });
        
        this.showTypingIndicator(true);
        
        try {
            if (this.chatService) {
                await this.chatService.sendMessage(message);
            } else {
                // Fallback to direct API call
                await this.sendMessageDirect(message);
            }
        } catch (error) {
            this.showError('Failed to send message: ' + error.message);
            this.showTypingIndicator(false);
        }
    }
    
    async sendMessageDirect(message) {
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message })
            });
            
            if (!response.ok) {
                throw new Error('Failed to get response');
            }
            
            const data = await response.json();
            this.showTypingIndicator(false);
            
            this.addMessageToUI({
                role: 'assistant',
                content: data.response,
                timestamp: new Date(),
                is_crisis: data.is_crisis
            });
            
            if (data.is_crisis) {
                this.showCrisisModal(data);
            }
            
        } catch (error) {
            this.showTypingIndicator(false);
            throw error;
        }
    }
    
    sendQuickMessage(message) {
        const messageInput = document.getElementById('messageInput');
        if (messageInput) {
            messageInput.value = message;
            this.sendMessage();
        }
    }
    
    addMessageToUI(message) {
        const chatMessages = document.getElementById('chatMessages');
        if (!chatMessages) return;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${message.role === 'user' ? 'user-message' : 'ai-message'}`;
        
        if (message.role === 'user') {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <p>${this.escapeHtml(message.content)}</p>
                    <span class="message-time">${this.formatTime(message.timestamp)}</span>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <p>${this.escapeHtml(message.content)}</p>
                    <span class="message-time">${this.formatTime(message.timestamp)}</span>
                </div>
            `;
        }
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    showTypingIndicator(show) {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.style.display = show ? 'flex' : 'none';
        }
    }
    
    newConversation() {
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
    }
    
    // Utility functions
    autoResizeTextarea(e) {
        const textarea = e.target;
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    formatTime(timestamp) {
        if (!timestamp) return 'Now';
        const date = new Date(timestamp);
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    
    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = show ? 'flex' : 'none';
        }
    }
    
    showError(message) {
        console.error('Error:', message);
        // You can implement a toast notification here
        alert('Error: ' + message);
    }
    
    showSuccess(message) {
        console.log('Success:', message);
        // You can implement a toast notification here
        alert(message);
    }
    
    showCrisisModal(data) {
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
    
    // Data management
    async loadUserData() {
        if (!this.isAuthenticated) return;
        
        try {
            // Load user's chat history and other data
            // This would typically make API calls to get user data
            console.log('Loading user data...');
        } catch (error) {
            console.error('Failed to load user data:', error);
        }
    }
    
    clearUserData() {
        // Clear any cached user data
        console.log('Clearing user data...');
    }
    
    // Resource functions (placeholders)
    showResources() {
        console.log('Showing resources...');
        // Implementation for showing resources modal
    }
    
    showChatHistory() {
        console.log('Showing chat history...');
        // Implementation for showing chat history modal
    }
    
    showUserProfile() {
        console.log('Showing user profile...');
        // Implementation for showing user profile modal  
    }
}

// Initialize the app
const app = new EnhancedMentalWellnessApp();

// Export for global access
window.app = app;

// Global functions for backward compatibility
window.showLoginModal = () => app.showLoginModal();
window.showChatInterface = (event) => app.showChatInterface(event);
window.startChat = () => app.startChat();
window.sendMessage = () => app.sendMessage();
window.sendQuickMessage = (message) => app.sendQuickMessage(message);
window.newConversation = () => app.newConversation();
window.showResources = () => app.showResources();
window.closeModal = (modalId) => app.closeModal(modalId);
window.switchAuthTab = (tab) => app.switchAuthTab(tab);
window.continueAnonymously = () => app.continueAnonymously();
window.toggleUserDropdown = () => app.toggleUserDropdown();
window.showChatHistory = () => app.showChatHistory();  
window.showUserProfile = () => app.showUserProfile();
window.signOut = () => app.handleSignOut();
window.signInWithGoogle = () => app.handleGoogleSignIn();

export default app;
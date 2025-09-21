// Enhanced Chat Service with Authentication and History
class ChatService {
    constructor(authService) {
        this.authService = authService;
        this.currentSession = null;
        this.chatHistory = [];
        this.isTyping = false;
        
        // Event listeners
        this.messageListeners = [];
        this.sessionListeners = [];
        this.historyListeners = [];
    }
    
    // ================================
    // EVENT MANAGEMENT
    // ================================
    
    addMessageListener(callback) {
        this.messageListeners.push(callback);
    }
    
    removeMessageListener(callback) {
        const index = this.messageListeners.indexOf(callback);
        if (index > -1) {
            this.messageListeners.splice(index, 1);
        }
    }
    
    notifyMessageListeners(message) {
        this.messageListeners.forEach(callback => callback(message));
    }
    
    addSessionListener(callback) {
        this.sessionListeners.push(callback);
    }
    
    notifySessionListeners(session) {
        this.sessionListeners.forEach(callback => callback(session));
    }
    
    addHistoryListener(callback) {
        this.historyListeners.push(callback);
    }
    
    notifyHistoryListeners(history) {
        this.historyListeners.forEach(callback => callback(history));
    }
    
    // ================================
    // SESSION MANAGEMENT
    // ================================
    
    async createNewSession(sessionType = 'general') {
        try {
            if (!this.authService.isAuthenticated()) {
                throw new Error('Authentication required');
            }
            
            const headers = await this.authService.getAuthHeaders();
            const response = await fetch('/api/chat/sessions', {
                method: 'POST',
                headers,
                body: JSON.stringify({ session_type: sessionType })
            });
            
            if (!response.ok) {
                throw new Error('Failed to create chat session');
            }
            
            const data = await response.json();
            this.currentSession = data.session;
            this.notifySessionListeners(this.currentSession);
            
            return this.currentSession;
            
        } catch (error) {
            console.error('Error creating chat session:', error);
            throw error;
        }
    }
    
    async loadSession(sessionId) {
        try {
            if (!this.authService.isAuthenticated()) {
                throw new Error('Authentication required');
            }
            
            const headers = await this.authService.getAuthHeaders();
            const response = await fetch(`/api/chat/sessions/${sessionId}`, {
                method: 'GET',
                headers
            });
            
            if (!response.ok) {
                throw new Error('Failed to load chat session');
            }
            
            const data = await response.json();
            this.currentSession = data.session;
            this.notifySessionListeners(this.currentSession);
            
            return this.currentSession;
            
        } catch (error) {
            console.error('Error loading chat session:', error);
            throw error;
        }
    }
    
    async getChatHistory(limit = 50, offset = 0) {
        try {
            if (!this.authService.isAuthenticated()) {
                return [];
            }
            
            const headers = await this.authService.getAuthHeaders();
            const response = await fetch(`/api/chat/sessions?limit=${limit}&offset=${offset}`, {
                method: 'GET',
                headers
            });
            
            if (!response.ok) {
                throw new Error('Failed to get chat history');
            }
            
            const data = await response.json();
            this.chatHistory = data.sessions;
            this.notifyHistoryListeners(this.chatHistory);
            
            return this.chatHistory;
            
        } catch (error) {
            console.error('Error getting chat history:', error);
            return [];
        }
    }
    
    async deleteSession(sessionId) {
        try {
            if (!this.authService.isAuthenticated()) {
                throw new Error('Authentication required');
            }
            
            const headers = await this.authService.getAuthHeaders();
            const response = await fetch(`/api/chat/sessions/${sessionId}`, {
                method: 'DELETE',
                headers
            });
            
            if (!response.ok) {
                throw new Error('Failed to delete chat session');
            }
            
            // Remove from chat history
            this.chatHistory = this.chatHistory.filter(session => session.id !== sessionId);
            this.notifyHistoryListeners(this.chatHistory);
            
            // Clear current session if it was deleted
            if (this.currentSession && this.currentSession.id === sessionId) {
                this.currentSession = null;
                this.notifySessionListeners(null);
            }
            
            return true;
            
        } catch (error) {
            console.error('Error deleting chat session:', error);
            return false;
        }
    }
    
    async searchChatHistory(query, limit = 20) {
        try {
            if (!this.authService.isAuthenticated() || !query.trim()) {
                return [];
            }
            
            const headers = await this.authService.getAuthHeaders();
            const response = await fetch(`/api/chat/search?q=${encodeURIComponent(query)}&limit=${limit}`, {
                method: 'GET',
                headers
            });
            
            if (!response.ok) {
                throw new Error('Failed to search chat history');
            }
            
            const data = await response.json();
            return data.results;
            
        } catch (error) {
            console.error('Error searching chat history:', error);
            return [];
        }
    }
    
    // ================================
    // MESSAGE HANDLING
    // ================================
    
    async sendMessage(content) {
        try {
            if (!content || !content.trim()) {
                throw new Error('Message content is required');
            }
            
            // For authenticated users
            if (this.authService.isAuthenticated()) {
                return await this.sendAuthenticatedMessage(content);
            } else {
                // Fall back to anonymous chat
                return await this.sendAnonymousMessage(content);
            }
            
        } catch (error) {
            console.error('Error sending message:', error);
            throw error;
        }
    }
    
    async sendAuthenticatedMessage(content) {
        try {
            // Ensure we have a current session
            if (!this.currentSession) {
                await this.createNewSession();
            }
            
            const headers = await this.authService.getAuthHeaders();
            
            // Show typing indicator
            this.setTyping(true);
            
            const response = await fetch(`/api/chat/sessions/${this.currentSession.id}/messages`, {
                method: 'POST',
                headers,
                body: JSON.stringify({ content: content.trim() })
            });
            
            this.setTyping(false);
            
            if (!response.ok) {
                const errorData = await response.json();
                
                if (response.status === 403) {
                    // Content blocked
                    throw new Error(errorData.reason || 'Message blocked for safety reasons');
                } else if (response.status === 429) {
                    // Rate limited
                    throw new Error('Too many messages. Please wait a moment before sending another message.');
                } else {
                    throw new Error(errorData.error || 'Failed to send message');
                }
            }
            
            const data = await response.json();
            
            // Update current session
            this.currentSession = data.session_updated;
            this.notifySessionListeners(this.currentSession);
            
            // Notify message listeners
            this.notifyMessageListeners({
                userMessage: data.user_message,
                aiMessage: data.ai_message,
                crisisIntervention: data.crisis_intervention,
                recommendedResources: data.recommended_resources,
                emotionAnalysis: data.emotion_analysis
            });
            
            return data;
            
        } catch (error) {
            this.setTyping(false);
            throw error;
        }
    }
    
    async sendAnonymousMessage(content) {
        try {
            // Use the legacy anonymous endpoint
            this.setTyping(true);
            
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ 
                    message: content.trim(),
                    session_id: this.getAnonymousSessionId()
                })
            });
            
            this.setTyping(false);
            
            if (!response.ok) {
                throw new Error('Failed to send message');
            }
            
            const data = await response.json();
            
            // Notify message listeners with anonymous format
            this.notifyMessageListeners({
                userMessage: { content: content.trim(), role: 'user' },
                aiMessage: { content: data.response, role: 'ai' },
                crisisIntervention: data.crisis_detected ? data.crisis_response : null,
                recommendedResources: data.resources || [],
                emotionAnalysis: data.emotion_analysis
            });
            
            return data;
            
        } catch (error) {
            this.setTyping(false);
            throw error;
        }
    }
    
    setTyping(isTyping) {
        this.isTyping = isTyping;
        // Trigger typing indicator update
        document.dispatchEvent(new CustomEvent('chatTypingChanged', { 
            detail: { isTyping } 
        }));
    }
    
    getAnonymousSessionId() {
        let sessionId = sessionStorage.getItem('anonymous_session_id');
        if (!sessionId) {
            sessionId = 'anon_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            sessionStorage.setItem('anonymous_session_id', sessionId);
        }
        return sessionId;
    }
    
    // ================================
    // UTILITY METHODS
    // ================================
    
    getCurrentSession() {
        return this.currentSession;
    }
    
    getChatHistoryCache() {
        return this.chatHistory;
    }
    
    isTypingIndicatorActive() {
        return this.isTyping;
    }
    
    // Clear all data (for sign out)
    clearData() {
        this.currentSession = null;
        this.chatHistory = [];
        this.isTyping = false;
    }
}

// Create and export singleton instance
let chatService = null;

export function initializeChatService(authService) {
    chatService = new ChatService(authService);
    return chatService;
}

export function getChatService() {
    if (!chatService) {
        throw new Error('Chat service not initialized. Call initializeChatService first.');
    }
    return chatService;
}

export default { initializeChatService, getChatService };
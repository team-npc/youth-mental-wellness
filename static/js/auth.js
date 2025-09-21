// Firebase Configuration and Authentication
import { initializeApp } from 'firebase/app';
import { 
    getAuth, 
    signInWithPopup, 
    GoogleAuthProvider, 
    createUserWithEmailAndPassword,
    signInWithEmailAndPassword,
    signOut,
    onAuthStateChanged,
    sendPasswordResetEmail,
    updateProfile
} from 'firebase/auth';

// Firebase configuration - loaded from server
let firebaseConfig = {};
let app, auth, googleProvider;

// Initialize Firebase with config from server
async function initializeFirebase() {
    try {
        const response = await fetch('/api/firebase-config');
        if (!response.ok) {
            throw new Error('Failed to load Firebase configuration');
        }
        
        firebaseConfig = await response.json();
        
        // Initialize Firebase
        app = initializeApp(firebaseConfig);
        auth = getAuth(app);
        googleProvider = new GoogleAuthProvider();
        
        // Configure Google provider
        googleProvider.setCustomParameters({
            prompt: 'select_account'
        });
        
        return true;
    } catch (error) {
        console.error('Firebase initialization error:', error);
        return false;
    }
}

class AuthService {
    constructor() {
        this.auth = null;
        this.currentUser = null;
        this.authStateListeners = [];
        this.initialized = false;
        
        // Initialize Firebase
        this.initialize();
    }
    
    async initialize() {
        const success = await initializeFirebase();
        if (success) {
            this.auth = auth;
            this.initialized = true;
            
            // Listen for auth state changes
            onAuthStateChanged(auth, (user) => {
                this.currentUser = user;
                this.notifyAuthStateListeners(user);
            });
        } else {
            console.error('Failed to initialize Firebase authentication');
        }
    }
    
    // Wait for initialization
    async waitForInitialization() {
        while (!this.initialized) {
            await new Promise(resolve => setTimeout(resolve, 100));
        }
    }
    
    // Add auth state listener
    addAuthStateListener(callback) {
        this.authStateListeners.push(callback);
        // Call immediately with current state
        callback(this.currentUser);
    }
    
    // Remove auth state listener
    removeAuthStateListener(callback) {
        const index = this.authStateListeners.indexOf(callback);
        if (index > -1) {
            this.authStateListeners.splice(index, 1);
        }
    }
    
    // Notify all listeners of auth state change
    notifyAuthStateListeners(user) {
        this.authStateListeners.forEach(callback => callback(user));
    }
    
    // Sign in with Google
    async signInWithGoogle() {
        try {
            await this.waitForInitialization();
            
            const result = await signInWithPopup(auth, googleProvider);
            const user = result.user;
            const token = await user.getIdToken();
            
            // Register/login with backend
            await this.registerOrLoginWithBackend(token, {
                display_name: user.displayName,
                photo_url: user.photoURL
            });
            
            return { success: true, user, token };
        } catch (error) {
            console.error('Google sign-in error:', error);
            return { success: false, error: error.message };
        }
    }
    
    // Sign up with email and password
    async signUpWithEmail(email, password, displayName = '') {
        try {
            await this.waitForInitialization();
            
            const result = await createUserWithEmailAndPassword(auth, email, password);
            const user = result.user;
            
            // Update profile with display name
            if (displayName) {
                await updateProfile(user, { displayName });
            }
            
            const token = await user.getIdToken();
            
            // Register with backend
            await this.registerOrLoginWithBackend(token, {
                display_name: displayName || email.split('@')[0]
            });
            
            return { success: true, user, token };
        } catch (error) {
            console.error('Email sign-up error:', error);
            return { success: false, error: error.message };
        }
    }
    
    // Sign in with email and password
    async signInWithEmail(email, password) {
        try {
            await this.waitForInitialization();
            
            const result = await signInWithEmailAndPassword(auth, email, password);
            const user = result.user;
            const token = await user.getIdToken();
            
            // Login with backend
            await this.registerOrLoginWithBackend(token);
            
            return { success: true, user, token };
        } catch (error) {
            console.error('Email sign-in error:', error);
            return { success: false, error: error.message };
        }
    }
    
    // Sign out
    async signOut() {
        try {
            await this.waitForInitialization();
            
            await signOut(auth);
            // Clear any stored user data
            localStorage.removeItem('mindmitra_user');
            return { success: true };
        } catch (error) {
            console.error('Sign-out error:', error);
            return { success: false, error: error.message };
        }
    }
    
    // Reset password
    async resetPassword(email) {
        try {
            await this.waitForInitialization();
            
            await sendPasswordResetEmail(auth, email);
            return { success: true };
        } catch (error) {
            console.error('Password reset error:', error);
            return { success: false, error: error.message };
        }
    }
    
    // Get current user token
    async getCurrentUserToken() {
        await this.waitForInitialization();
        
        if (this.currentUser) {
            try {
                return await this.currentUser.getIdToken();
            } catch (error) {
                console.error('Error getting user token:', error);
                return null;
            }
        }
        return null;
    }
    
    // Register or login with backend
    async registerOrLoginWithBackend(token, additionalData = {}) {
        try {
            // Try login first
            const loginResponse = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ firebase_token: token })
            });
            
            if (loginResponse.ok) {
                const loginData = await loginResponse.json();
                localStorage.setItem('mindmitra_user', JSON.stringify(loginData.user));
                return loginData;
            }
            
            // If login failed, try registration
            const registerResponse = await fetch('/api/auth/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    firebase_token: token,
                    ...additionalData,
                    terms_accepted: true,
                    privacy_policy_accepted: true
                })
            });
            
            if (registerResponse.ok) {
                const registerData = await registerResponse.json();
                localStorage.setItem('mindmitra_user', JSON.stringify(registerData.user));
                return registerData;
            }
            
            throw new Error('Failed to register or login with backend');
            
        } catch (error) {
            console.error('Backend auth error:', error);
            throw error;
        }
    }
    
    // Get stored user data
    getStoredUser() {
        try {
            const userData = localStorage.getItem('mindmitra_user');
            return userData ? JSON.parse(userData) : null;
        } catch (error) {
            console.error('Error getting stored user:', error);
            return null;
        }
    }
    
    // Check if user is authenticated
    async isAuthenticated() {
        await this.waitForInitialization();
        return this.currentUser !== null;
    }
    
    // Get authenticated API headers
    async getAuthHeaders() {
        const token = await this.getCurrentUserToken();
        return {
            'Content-Type': 'application/json',
            'Authorization': token ? `Bearer ${token}` : ''
        };
    }
}

// Create and export singleton instance
const authService = new AuthService();
export default authService;
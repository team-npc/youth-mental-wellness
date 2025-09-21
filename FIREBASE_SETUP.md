# Firebase Authentication Setup Guide

## 🔥 Firebase Project Setup

### Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Create a project" or "Add project"
3. Enter project name: `mindmitra-mental-wellness`
4. Enable Google Analytics (optional but recommended)
5. Choose your Analytics account or create new one
6. Click "Create project"

### Step 2: Enable Authentication

1. In your Firebase project, go to **Authentication** > **Sign-in method**
2. Enable the following providers:
   - **Email/Password** - Click "Enable" toggle
   - **Google** - Click "Enable" and configure:
     - Project support email: your-email@domain.com
     - Click "Save"

### Step 3: Get Firebase Configuration

1. Go to **Project Settings** (gear icon) > **General**
2. Scroll down to "Your apps" section
3. Click "Add app" > Web icon `</>`
4. Register app:
   - App nickname: `MindMitra Web App`
   - Check "Also set up Firebase Hosting" (optional)
   - Click "Register app"
5. Copy the Firebase configuration object:

```javascript
const firebaseConfig = {
  apiKey: "your-api-key-here",
  authDomain: "your-project.firebaseapp.com", 
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "your-app-id"
};
```

### Step 4: Update Frontend Configuration

1. Open `static/js/auth.js`
2. Replace the `firebaseConfig` object with your actual configuration:

```javascript
const firebaseConfig = {
    apiKey: "your-actual-api-key",
    authDomain: "mindmitra-mental-wellness.firebaseapp.com",
    projectId: "mindmitra-mental-wellness", 
    storageBucket: "mindmitra-mental-wellness.appspot.com",
    messagingSenderId: "your-sender-id",
    appId: "your-app-id"
};
```

### Step 5: Configure Authorized Domains

1. In Firebase Console, go to **Authentication** > **Settings** > **Authorized domains**
2. Add your domains:
   - `localhost` (for development)
   - `127.0.0.1` (for development)
   - Your production domain when ready

### Step 6: Generate Service Account (Optional)

For server-side Firebase Admin SDK:

1. Go to **Project Settings** > **Service accounts**
2. Click "Generate new private key"
3. Download the JSON file
4. Save it securely in your project root as `firebase-service-account.json`
5. Update `.env` file:
   ```
   FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json
   ```

**⚠️ IMPORTANT**: Never commit service account files to version control!

## 🔐 Security Rules

### Authentication Security Best Practices

1. **Email Verification**: Users should verify email addresses
2. **Password Policy**: Enforce strong passwords
3. **Rate Limiting**: Prevent abuse with Firebase App Check
4. **Domain Restrictions**: Only allow authorized domains

## 🚀 Testing Authentication

### Manual Testing Steps

1. **Start the Application**:
   ```bash
   python app.py
   ```

2. **Open Browser**: Go to `http://localhost:5000`

3. **Test Google Sign-In**:
   - Click "Sign in with Google" button
   - Complete Google OAuth flow
   - Verify user is registered in backend
   - Check browser developer console for any errors

4. **Test Email Sign-Up**:
   - Fill in email, password, display name
   - Submit form
   - Check Firebase Authentication console for new user
   - Verify user appears in your database

5. **Test Sign-Out**:
   - Click sign-out button
   - Verify user is logged out
   - Check that UI returns to anonymous state

### Debugging Common Issues

#### Issue: "Firebase not initialized"
**Solution**: Check that Firebase configuration is correct and all required fields are filled.

#### Issue: "Invalid API key"
**Solution**: Verify the API key in your Firebase config matches the one in Firebase Console.

#### Issue: "Domain not authorized" 
**Solution**: Add your domain to Firebase Console > Authentication > Settings > Authorized domains.

#### Issue: "User not found in backend"
**Solution**: Check that the `/api/auth/register` and `/api/auth/login` endpoints are working correctly.

## 📊 Firebase Analytics Setup (Optional)

### Enable Analytics

1. In Firebase Console, go to **Analytics**
2. Click "Enable Google Analytics"
3. Choose or create Analytics account
4. Configure data sharing settings

### Track User Engagement

The app automatically tracks:
- User sign-ups and sign-ins
- Chat session creation
- Message sending
- Crisis interventions
- Resource access

## 🔒 Privacy and Compliance

### Data Handling

1. **User Data**: Stored securely in Firebase Authentication
2. **Chat Data**: Stored in your application database
3. **Analytics**: Anonymized usage data only
4. **Retention**: Configurable data retention periods

### GDPR Compliance

- Users can delete their account and all data
- Clear privacy policy and terms of service
- Data export functionality available
- User consent tracking implemented

## 🛠️ Development vs Production

### Development Setup
- Use `localhost` and `127.0.0.1` domains
- Enable debug mode in Firebase
- Use test Google accounts

### Production Setup
- Add production domain to authorized domains
- Secure service account file
- Enable Firebase App Check for additional security
- Configure proper CORS settings
- Use environment variables for all secrets

## 📝 Configuration Checklist

- [ ] Firebase project created
- [ ] Authentication providers enabled (Google, Email/Password)
- [ ] Firebase config copied to `auth.js`
- [ ] Authorized domains configured
- [ ] Service account generated (optional)
- [ ] Environment variables set
- [ ] Test authentication flows
- [ ] Verify backend integration
- [ ] Check error handling
- [ ] Test on different browsers

## 🆘 Support

If you encounter issues:

1. Check Firebase Console logs
2. Check browser developer console
3. Check Python application logs
4. Verify all configuration steps
5. Test with a fresh browser session

## 🔗 Useful Links

- [Firebase Authentication Documentation](https://firebase.google.com/docs/auth)
- [Firebase JavaScript SDK](https://firebase.google.com/docs/auth/web/start)
- [Firebase Admin SDK for Python](https://firebase.google.com/docs/admin/setup)
- [Firebase Security Rules](https://firebase.google.com/docs/rules)
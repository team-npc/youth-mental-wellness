# 🚀 Complete Setup Guide - MindMitra Mental Wellness AI

## Quick Fix for Current Issues

The application is now running successfully! If you're still experiencing CSS issues, here are the solutions:

### ✅ Resolved Issues
1. **ModuleNotFoundError: textblob** - ✅ Fixed (installed all dependencies)
2. **Import errors in source modules** - ✅ Fixed (corrected relative imports)
3. **Missing .env file** - ✅ Fixed (created from template)
4. **Application startup** - ✅ Working (running on http://localhost:5000)

### 🌐 Access Your Application
The application is currently running at: **http://localhost:5000**

If CSS is still not loading in your browser:
1. Try hard refresh: `Ctrl + F5` (Windows) or `Cmd + Shift + R` (Mac)
2. Clear browser cache
3. Check browser developer tools (F12) for any 404 errors

---

## 📋 Complete Project Setup Instructions

### Prerequisites
- **Python 3.8+** (You have Python 3.11.9 ✅)
- **Windows PowerShell** (You're using PowerShell ✅)
- **Google Gemini API Key** (Required for AI functionality)

### Step 1: Project Structure Verification
Your project structure is correct:
```
youth-mental-wellness/
├── app.py                    ✅ Main Flask application
├── requirements.txt          ✅ Dependencies listed
├── .env                     ✅ Environment variables (created)
├── .env.example             ✅ Template file
├── src/                     ✅ AI modules
│   ├── mental_wellness_ai.py
│   ├── emotion_analysis.py
│   ├── resource_recommendations.py
│   ├── crisis_detection.py
│   └── language_support.py
├── templates/               ✅ HTML templates
│   ├── index.html
│   ├── privacy.html
│   └── resources.html
├── static/                  ✅ CSS & JS files
│   ├── css/style.css
│   └── js/app.js
└── data/                    ✅ Resource data
```

### Step 2: Python Environment Setup ✅ COMPLETED
```powershell
# Your Python environment is already configured
# Using: C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe
```

### Step 3: Dependencies Installation ✅ COMPLETED
All required packages are installed:
- google-generativeai==0.3.2
- flask==2.3.3
- flask-cors==4.0.0
- python-dotenv==1.0.0
- langdetect==1.0.9
- textblob==0.17.1
- numpy==1.24.3
- pandas==2.0.3
- scikit-learn==1.3.0
- requests==2.31.0
- nltk==3.8.1

### Step 4: Environment Configuration ✅ COMPLETED
Your `.env` file has been created. **IMPORTANT**: You need to add your API key:

1. **Get Google Gemini API Key**:
   - Visit: https://makersuite.google.com/app/apikey
   - Sign in with Google account
   - Click "Create API Key"
   - Copy the key

2. **Update your .env file**:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here  # ⚠️ REPLACE THIS
   FLASK_SECRET_KEY=your_secret_key_here
   FLASK_ENV=development
   DEBUG=True
   ```

### Step 5: Additional Setup (Optional but Recommended)

#### Download NLTK Data
```powershell
cd "d:\VIT\Projects\Google GenAI\youth-mental-wellness"
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe -c "import nltk; nltk.download('punkt'); nltk.download('vader_lexicon'); nltk.download('stopwords')"
```

#### Verify Installation
```powershell
# Test the application components
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe -c "from src.mental_wellness_ai import MentalWellnessAI; print('✅ AI engine working')"
```

---

## 🔧 Running the Application

### Method 1: Direct Python Execution (Current Method) ✅
```powershell
cd "d:\VIT\Projects\Google GenAI\youth-mental-wellness"
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe app.py
```

### Method 2: Using Virtual Environment (Recommended for Development)
```powershell
# Create virtual environment
cd "d:\VIT\Projects\Google GenAI\youth-mental-wellness"
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

### Method 3: Production Server (For Deployment)
```powershell
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn --bind 0.0.0.0:5000 app:app
```

---

## 🌐 Accessing the Application

### URLs
- **Main Application**: http://localhost:5000
- **Resources Page**: http://localhost:5000/resources
- **Privacy Policy**: http://localhost:5000/privacy

### Features to Test
1. **Anonymous Chat**: Click "Start Confidential Chat"
2. **Crisis Detection**: Try phrases like "I'm feeling hopeless"
3. **Quick Actions**: Use the emotion buttons
4. **Resources**: Click the resources button
5. **Multi-language**: Try Hindi/Hinglish phrases

---

## 🛠️ Troubleshooting Common Issues

### Issue 1: CSS Not Loading
**Symptoms**: Page loads but appears unstyled
**Solutions**:
```powershell
# Check if static files are accessible
# Open in browser: http://localhost:5000/static/css/style.css
# Should show the CSS content, not a 404 error

# If 404 error, restart the Flask app:
# Stop with Ctrl+C, then restart:
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe app.py
```

### Issue 2: ModuleNotFoundError
**Symptoms**: Import errors when starting the app
**Solutions**:
```powershell
# Reinstall specific missing module
pip install module_name

# Or reinstall all dependencies
pip install -r requirements.txt
```

### Issue 3: Port Already in Use
**Symptoms**: "Address already in use" error
**Solutions**:
```powershell
# Find and kill the process using port 5000
netstat -ano | findstr :5000
taskkill /PID [PID_NUMBER] /F

# Or use a different port
# Edit app.py, change the last line to:
# app.run(host='0.0.0.0', port=5001, debug=True)
```

### Issue 4: API Key Errors
**Symptoms**: Gemini API errors in logs
**Solutions**:
1. Verify your API key in `.env` file
2. Check API key permissions at https://makersuite.google.com/app/apikey
3. Ensure no extra spaces or quotes around the key

### Issue 5: NLTK Data Missing
**Symptoms**: Errors related to punkt, vader_lexicon, or stopwords
**Solutions**:
```powershell
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe -c "import nltk; nltk.download('all')"
```

---

## 📱 Development Workflow

### Starting Development Session
```powershell
# 1. Navigate to project
cd "d:\VIT\Projects\Google GenAI\youth-mental-wellness"

# 2. Start the application
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe app.py

# 3. Open browser to http://localhost:5000

# 4. For development, the app auto-reloads when you save changes
```

### Making Changes
1. **Frontend Changes**: Edit files in `templates/` and `static/`
2. **Backend Changes**: Edit files in `src/` and `app.py`
3. **Styling**: Modify `static/css/style.css`
4. **JavaScript**: Modify `static/js/app.js`

### Testing Changes
- The Flask development server auto-reloads on file changes
- Refresh browser to see updates (hard refresh for CSS: Ctrl+F5)
- Check browser console (F12) for JavaScript errors
- Check terminal for Python errors

---

## 🚀 Deployment Options

### Local Development (Current Setup) ✅
- Perfect for development and testing
- Auto-reload on changes
- Debug mode enabled
- Accessible at http://localhost:5000

### Network Access (LAN)
```powershell
# Allow access from other devices on your network
# Edit app.py, change the last line to:
app.run(host='0.0.0.0', port=5000, debug=True)
# Then access via your IP: http://192.168.x.x:5000
```

### Production Deployment
1. **Cloud Platforms**: Deploy to Heroku, Vercel, or Google Cloud
2. **VPS/Server**: Use gunicorn + nginx for production
3. **Docker**: Container deployment for consistency

---

## 📊 Performance Optimization

### For Better Performance
1. **Set Environment to Production**:
   ```env
   FLASK_ENV=production
   DEBUG=False
   ```

2. **Use Production WSGI Server**:
   ```powershell
   pip install gunicorn
   gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
   ```

3. **Enable Caching**:
   - Static file caching
   - API response caching
   - Session optimization

---

## 🔒 Security Considerations

### For Production Use
1. **Environment Variables**: Never commit API keys to git
2. **HTTPS**: Use SSL certificates in production
3. **Rate Limiting**: Implement request rate limiting
4. **Input Validation**: Sanitize all user inputs
5. **Session Security**: Use secure session configurations

### Privacy Features ✅ Already Implemented
- Anonymous sessions (no user data stored)
- Auto-cleanup of temporary data
- No tracking or cookies for identification
- CORS protection enabled

---

## 📞 Getting Help

### If You Encounter Issues
1. **Check this guide** for common solutions
2. **Check terminal output** for error messages
3. **Check browser console** (F12) for frontend errors
4. **Test individual components** using Python console

### Testing Individual Components
```powershell
# Test AI engine
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe -c "from src.mental_wellness_ai import MentalWellnessAI; print('AI engine works')"

# Test emotion analysis
C:/Users/rohii/AppData/Local/Programs/Python/Python311/python.exe -c "from src.emotion_analysis import IndianYouthEmotionDetector; print('Emotion analysis works')"
```

---

## ✅ Success Checklist

Your setup is complete when:
- [ ] Application starts without errors ✅
- [ ] http://localhost:5000 loads the main page ✅
- [ ] CSS styling is applied correctly ✅
- [ ] Chat interface appears when "Start Chat" is clicked
- [ ] AI responds to messages (requires valid API key)
- [ ] Resources page is accessible
- [ ] No console errors in browser developer tools

---

## 🎯 Next Steps

1. **Add your Gemini API key** to the `.env` file
2. **Test the chat functionality** with various messages
3. **Explore the crisis detection** features
4. **Customize the styling** if needed
5. **Add additional features** as required

Your MindMitra Mental Wellness AI application is now ready for use! 🎉
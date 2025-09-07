
# 🚀 NutriApp

## 📌 Introduce
Backend API for Nutri App – supports food management, calorie tracking, AI
EXAMPLE VALUE IN API_EXAMPLE.md
--
## 🛠 Requirements
- Python 3.13+
- PostgreSQL 17.4 (or compatible version)
## 📥 Setting up
Create a virtual environment
```bash
python -m venv venv
```
Install dependencies
```bash
pip install -r requirements.txt
```
## How To Run
To run the application, use the following command:
```bash
python -m uvicorn main:app --reload
```
The API will be available at http://127.0.0.1:8000. 
Swagger Docs: http://127.0.0.1:8000/docs.

## ⚙️ Environment Variables
Create a .env file in the project root and add the following variables:
```bash
# Database
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=FastAPI

# JWT
SECRET_KEY=your_secret_key_here
REFRESH_SECRET_KEY=your_refresh_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# AI Model
MODEL_API_KEY=your_model_api_key
MODEL_API_URL=your_model_api_url

# Google OAuth
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# Apple OAuth
APPLE_CLIENT_ID=your_client_id
APPLE_TEAM_ID=your_team_id
APPLE_KEY_ID=your_key_id
APPLE_PRIVATE_KEY_PATH=AuthKey_YOUR_KEY_ID.p8
APPLE_REDIRECT_URI=http://localhost:8000/auth/apple/callback

# Gemini
GEMINI_API_KEY=your_gemini_api_key

# Rate limiting
AUTH_RATE_LIMIT=3
AUTH_TIME_WINDOW_SECONDS=60
PREMIUM_RATE_LIMIT=5
PREMIUM_TIME_WINDOW_SECONDS=60

# Storage
UPLOAD_DIR=C:\DB_Storage

# AI Prompt
FOOD_ANALYSIS_PROMPT="""
You are a nutrition expert.
Analyze this food image and return a JSON with the structure:
{
  "food_name": string,
  "nutrition": {
    "protein": number,
    "fat": number,
    "carbs": number,
    "fiber": number,
    "sugar": number,
    "kcal": number
  },
  "regions": [
    {"label": "protein", "coords": [x1, y1, x2, y2]},
    {"label": "fat", "coords": [x1, y1, x2, y2]},
    {"label": "carbs", "coords": [x1, y1, x2, y2]}
  ]
}
Only return JSON, no explanation.
Mark fat/carbs/protein regions directly on the image and return the updated image.
"""
```
## 📂 Project Structure
```bash
├── 📁 .git/ 🚫 (auto-hidden)
├── 📁 DTO/
│   ├── 📁 requests/
│   │   ├── 📁 __pycache__/ 🚫 (auto-hidden)
│   │   ├── 🐍 food_request.py
│   │   └── 🐍 user_request.py
│   └── 📁 responses/
│       ├── 📁 __pycache__/ 🚫 (auto-hidden)
│       ├── 🐍 food_response.py
│       └── 🐍 user_response.py
├── 📁 __pycache__/ 🚫 (auto-hidden)
├── 📁 ai/
│   └── 🐍 __init__.py
├── 📁 app/
│   └── 📁 models/
│       ├── 📁 __pycache__/ 🚫 (auto-hidden)
│       ├── 🐍 foods.py
│       └── 🐍 users.py
├── 📁 core/
│   ├── 📁 __pycache__/ 🚫 (auto-hidden)
│   ├── 🐍 ai.py
│   ├── 🐍 config.py
│   └── 🐍 database.py
├── 📁 router/
│   ├── 📁 __pycache__/ 🚫 (auto-hidden)
│   ├── 🐍 ai.py
│   ├── 🐍 food_router.py
│   └── 🐍 user_router.py
├── 📁 services/
│   ├── 📁 __pycache__/ 🚫 (auto-hidden)
│   ├── 🐍 __init__.py
│   ├── 🐍 apple_oauth.py
│   ├── 🐍 foods_service.py
│   └── 🐍 oauth.py
├── 🔒 .env 🚫 (auto-hidden)
├── 🚫 .gitignore
├── 📖 README.md
├── 🐍 main.py
└── 📄 requirements.txt
```

---

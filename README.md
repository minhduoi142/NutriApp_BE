
# 🚀 NutriAPP

## 📌 Introduce
Backend API for Nutri App – supports food management, calorie tracking, AI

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

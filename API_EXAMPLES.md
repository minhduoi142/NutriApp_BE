# 📖 API Examples – NutriApp

This document provides example requests and responses for the NutriApp API.  
All endpoints that require authentication must include the `Authorization` header:

```http
Authorization: Bearer <access_token>
```
## 👤 User Router
1. Register User
--
Endpoint:
```
POST /users/register
```

Example Request:
```
{
  "email": "john@example.com",
  "password": "Password123!",
  "full_name": "John Doe"
}
```

Example Response:
```
{
  "id": 1,
  "email": "john@example.com",
  "full_name": "John Doe",
  "created_at": "2025-09-07T08:00:00"
}
```

Error Example (Email already exists):
```
{
  "detail": "Email already registered"
}
```
2. Login User
--
Endpoint:
```
POST /users/login
```
Example Request:
```
{
  "email": "john@example.com",
  "password": "Password123!"
}
```

Example Response:
```
{
  "access_token": "<jwt_token>",
  "refresh_token": "<refresh_token>",
  "token_type": "bearer"
}
```

Error Example (Invalid credentials):
```
{
  "detail": "Invalid email or password"
}
```

  3. Guest Login
 --
Endpoint:
```
POST /users/guest-login
```
Example Request:
```
{
  "nickname": "Guest123"
}
```

Example Response:
```
{
  "access_token": "<jwt_token>",
  "refresh_token": "<refresh_token>",
  "token_type": "bearer",
  "user": {
    "id": 99,
    "nickname": "Guest123",
    "created_at": "2025-09-07T08:30:00"
  }
}
```
4. Get Current User
--
Endpoint:
```
GET /users/me
```
Example Request:
```
GET /users/me
```
Authorization: Bearer <access_token>


Example Response:
```
{
  "id": 1,
  "email": "john@example.com",
  "full_name": "John Doe",
  "created_at": "2025-09-07T08:00:00"
}
```
5. OAuth Login (Google / Apple)
--
Endpoint:
```
POST /auth/google
POST /auth/apple
```
Example Request:
```
{
  "code": "<oauth_authorization_code>"
}
```

Example Response:
```
{
  "access_token": "<jwt_token>",
  "refresh_token": "<refresh_token>",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "full_name": "John Doe"
  }
}
```
## 🍽️ Foods Router
1. Get All Foods (Paginated)
--
Endpoint:
```
GET /foods/all?offset=0&limit=5
```
Example Request:
```
GET /foods/all?offset=0&limit=5
Authorization: Bearer <access_token>
```

Example Response:
```
[
  {
    "name": "Grilled Chicken Breast",
    "kcal": 165,
    "burn": 0,
    "size": 100,
    "protein": 31.0,
    "carbs": 0.0,
    "fats": 3.6,
    "fiber": 0.0,
    "sugar": 0.0,
    "regions": {
      "protein": [10, 20, 50, 80],
      "fat": [60, 30, 120, 100]
    },
    "created_at": "2025-09-07T10:30:00"
  },
  {
    "name": "Rice (White, Cooked)",
    "kcal": 130,
    "burn": 0,
    "size": 100,
    "protein": 2.7,
    "carbs": 28.0,
    "fats": 0.3,
    "fiber": 0.4,
    "sugar": 0.1,
    "regions": null,
    "created_at": "2025-09-07T09:15:00"
  }
]
```
2. Get Food by ID
--
Endpoint:
```
GET /foods/{food_id}
```
Example Request:
```
GET /foods/1
Authorization: Bearer <access_token>
```

Example Response:
```
{
  "name": "Grilled Chicken Breast",
  "kcal": 165,
  "burn": 0,
  "size": 100,
  "protein": 31.0,
  "carbs": 0.0,
  "fats": 3.6,
  "fiber": 0.0,
  "sugar": 0.0,
  "regions": {
    "protein": [10, 20, 50, 80],
    "fat": [60, 30, 120, 100]
  },
  "created_at": "2025-09-07T10:30:00"
}
```

Error Example:
```
{
  "detail": "Food not found"
}
```
3. Delete Food by ID
--
Endpoint:
```
DELETE /foods/{food_id}
```
Example Request:
```
DELETE /foods/1
Authorization: Bearer <access_token>
```

Example Response:
```
204 No Content
```

Error Example:
```
{
  "detail": "Food not found"
}
```
## 🤖 AI Router
1. Analyze Food Image

Endpoint:
POST /ai/analyze-image

Example Request (multipart/form-data):

POST /ai/analyze-image
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: chicken_breast.jpg


Example Response:

{
  "food_name": "Grilled Chicken Breast",
  "nutrition": {
    "protein": 31.0,
    "fat": 3.6,
    "carbs": 0.0,
    "fiber": 0.0,
    "sugar": 0.0,
    "kcal": 165
  },
  "regions": [
    {"label": "protein", "coords": [10, 20, 50, 80]},
    {"label": "fat", "coords": [60, 30, 120, 100]},
    {"label": "carbs", "coords": [0, 0, 0, 0]}
  ],
  "image_url": "http://localhost:8000/uploads/chicken_breast_annotated.jpg"
}


Error Example (Invalid File):

{
  "detail": "Invalid image file"
}

2. AI Chat

Endpoint:
POST /ai/chat

Example Request:

{
  "message": "How many calories in 100g of cooked rice?"
}


Example Response:

{
  "reply": "100g of cooked white rice contains approximately 130 kcal, 2.7g protein, 28g carbs, 0.3g fat."
}

🔒 Security Notes

All endpoints that modify or read user-specific data require JWT authentication.

Users can only access their own food records.

Pagination limits enforced on /foods/all (max limit = 10).

AI endpoints require valid access token for personalized logging/rate-limiting.

📝 TODO / Planned Endpoints

POST /foods → Create food entry (with optional image upload).

PATCH /foods/{food_id} → Update food details (partial update).

Soft-delete support (deleted_at field).

Caching for frequently accessed foods.

Background tasks for AI post-processing (image annotation, nutrition logging).

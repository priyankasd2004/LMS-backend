# lms_auth — Django Authentication App

A plug-and-play authentication app for your NexLoop LMS Django project.

---

## Features
- Custom `LMSUser` model (username + email login, role-based: Student / Instructor / Admin)
- JWT authentication via `djangorestframework-simplejwt`
- Register, Login, Logout endpoints
- Email verification flow
- Password change & reset flow
- Django Admin integration

---

## 1. Install dependencies

```bash
pip install djangorestframework djangorestframework-simplejwt Pillow
```

---

## 2. Copy the app into your project

Place the `lms_auth/` folder next to your `manage.py`.

---

## 3. Update `settings.py`

```python
INSTALLED_APPS = [
    ...
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",   # for logout blacklisting
    "lms_auth",
]

# Point Django at your custom user model
AUTH_USER_MODEL = "lms_auth.LMSUser"

# DRF defaults
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

# JWT settings (tweak as needed)
from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME":  timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS":  True,
    "BLACKLIST_AFTER_ROTATION": True,
}

# Media files (for profile pictures)
MEDIA_URL  = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

---

## 4. Update `urls.py` (project-level)

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/",      admin.site.urls),
    path("api/auth/",   include("lms_auth.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 5. Run migrations

```bash
python manage.py makemigrations lms_auth
python manage.py migrate
python manage.py createsuperuser
```

---

## API Endpoints

| Method | URL | Auth required | Description |
|--------|-----|---------------|-------------|
| POST | `/api/auth/register/` | No | Create account |
| POST | `/api/auth/login/` | No | Get JWT tokens |
| POST | `/api/auth/logout/` | Yes | Blacklist refresh token |
| POST | `/api/auth/token/refresh/` | No | Refresh access token |
| GET/PUT | `/api/auth/profile/` | Yes | View / update profile |
| POST | `/api/auth/change-password/` | Yes | Change password |
| GET | `/api/auth/verify-email/<token>/` | No | Verify email address |
| POST | `/api/auth/password-reset/` | No | Request reset link |
| POST | `/api/auth/password-reset/confirm/` | No | Set new password |

---

## Sample Register Payload

```json
{
  "username":      "john_doe",
  "email":         "john@example.com",
  "first_name":    "John",
  "last_name":     "Doe",
  "role":          "student",
  "phone_number":  "+1234567890",
  "institution":   "MIT",
  "password":      "StrongPass@123",
  "password2":     "StrongPass@123"
}
```

## Sample Login Payload

```json
{
  "username": "john_doe",
  "password": "StrongPass@123"
}
```

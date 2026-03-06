# lms_notifications — Django Notification App

---

## 1. Add to `settings.py`
```python
INSTALLED_APPS += ["lms_notifications"]
```

## 2. Add to project `urls.py`
```python
path("api/notifications/", include("lms_notifications.urls")),
```

## 3. Run migrations
```bash
python manage.py makemigrations lms_notifications
python manage.py migrate
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/notifications/` | Get all my notifications |
| GET | `/api/notifications/?is_read=false` | Get unread only |
| GET | `/api/notifications/unread-count/` | Get unread count (bell icon) |
| POST | `/api/notifications/<id>/read/` | Mark one as read |
| POST | `/api/notifications/mark-all-read/` | Mark all as read |
| DELETE | `/api/notifications/<id>/delete/` | Delete one |
| DELETE | `/api/notifications/delete-all/` | Delete all |
| GET/PUT | `/api/notifications/preferences/` | View/update preferences |

---

## How to Send Notifications from Other Apps

```python
from lms_notifications.utils import (
    notify_welcome,
    notify_new_enrollment,
    notify_course_published,
    notify_new_lecture,
    notify_course_completed,
    notify_new_review,
    notify_quiz_result,
    notify_certificate_issued,
)

# When user registers → in lms_auth/views.py
notify_welcome(user)

# When student enrolls → in lms_courses/views.py
notify_new_enrollment(student, course)

# When course published
notify_course_published(course)

# When new lecture added
notify_new_lecture(course, lecture)

# When course completed
notify_course_completed(student, course)

# When review added
notify_new_review(review)

# When quiz attempted
notify_quiz_result(student, quiz_title, passed=True, score=85)

# When certificate issued
notify_certificate_issued(student, course)
```

---

## Notification Types

| Type | Who Gets It | When |
|------|------------|------|
| welcome | Student/Instructor | On registration |
| new_enrollment | Student + Instructor | Student enrolls |
| course_published | Instructor | Course goes live |
| new_lecture | All enrolled students | New lecture added |
| course_completed | Student | 100% progress |
| new_review | Instructor | Student reviews |
| quiz_passed | Student | Quiz passed |
| quiz_failed | Student | Quiz failed |
| certificate_issued | Student | Certificate ready |

# lms_courses — Django Course App

Complete course management app for your NexLoop LMS.

---

## Models Included

| Model | Purpose |
|-------|---------|
| Category | Course categories (Web Dev, AI, etc.) |
| Course | Main course with all details |
| Section | Chapters inside a course |
| Lecture | Individual lessons inside a section |
| Enrollment | Student enrolled in a course |
| LectureProgress | Track which lectures student completed |
| Review | Student reviews and ratings |

---

## 1. Add to `settings.py`

```python
INSTALLED_APPS = [
    ...
    "lms_auth",
    "lms_courses",   # ← add this
]
```

---

## 2. Add to project `urls.py`

```python
urlpatterns = [
    path("admin/",      admin.site.urls),
    path("api/auth/",   include("lms_auth.urls")),
    path("api/courses/", include("lms_courses.urls")),  # ← add this
]
```

---

## 3. Run migrations

```bash
python manage.py makemigrations lms_courses
python manage.py migrate
```

---

## API Endpoints

### Public (no login needed)
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/courses/` | List all published courses |
| GET | `/api/courses/<slug>/` | Course full details |
| GET | `/api/courses/categories/` | List all categories |
| GET | `/api/courses/<id>/reviews/` | Course reviews |

### Instructor only
| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/courses/create/` | Create new course |
| PUT | `/api/courses/<id>/edit/` | Update course |
| POST | `/api/courses/<id>/publish/` | Publish course |
| GET | `/api/courses/my-courses/` | My courses list |
| POST | `/api/courses/<id>/sections/` | Add section |
| POST | `/api/courses/sections/<id>/lectures/` | Add lecture |

### Student only
| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/courses/<id>/enroll/` | Enroll in course |
| GET | `/api/courses/my-enrollments/` | My enrolled courses |
| POST | `/api/courses/lectures/<id>/complete/` | Mark lecture done |
| POST | `/api/courses/<id>/reviews/add/` | Add review |

---

## Course Flow

```
Instructor creates course (draft)
        ↓
Adds sections & lectures
        ↓
Publishes course
        ↓
Student enrolls
        ↓
Student watches lectures → marks complete
        ↓
Student completes course 🎉
        ↓
Student leaves review ⭐
```

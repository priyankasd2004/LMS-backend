# lms_dashboard — Django Dashboard App

3 dashboards in one app — Student, Instructor, Admin.
No extra models needed — uses data from all other apps.

---

## 1. Add to `settings.py`
```python
INSTALLED_APPS += ["lms_dashboard"]
```

## 2. Add to project `urls.py`
```python
path("api/dashboard/", include("lms_dashboard.urls")),
```

## 3. Run migrations
```bash
python manage.py makemigrations lms_dashboard
python manage.py migrate
```

---

## API Endpoints

| Method | URL | Who Can Access |
|--------|-----|---------------|
| GET | `/api/dashboard/student/` | Student only |
| GET | `/api/dashboard/instructor/` | Instructor only |
| GET | `/api/dashboard/admin/` | Admin only |

All endpoints need Bearer Token in Authorization header.

---

## Student Dashboard Returns:
- Profile info
- Total enrolled, completed, in-progress courses
- Total learning hours
- Course wise progress %
- Recent notifications

## Instructor Dashboard Returns:
- Total courses, published, draft
- Total students across all courses
- Total earnings & this month earnings
- Average rating
- Per course stats
- Recent enrollments
- Recent reviews

## Admin Dashboard Returns:
- Total users, students, instructors
- New users this week/month
- Total courses, enrollments
- Platform revenue stats
- Top 5 courses by enrollment
- Top 5 instructors by students
- Recent orders

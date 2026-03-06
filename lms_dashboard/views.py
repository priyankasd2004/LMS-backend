
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from lms_auth.models import LMSUser
from lms_courses.models import Course, Enrollment, LectureProgress, Review
from lms_notifications.models import Notification


# ── Custom Permissions ─────────────────────────────────────────────────────────
class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class IsInstructor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "instructor"


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "admin"


# ══════════════════════════════════════════════════════════════════════════════
# STUDENT DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
class StudentDashboardView(APIView):
    """Complete dashboard for logged-in student."""
    permission_classes = [IsStudent]

    def get(self, request):
        student = request.user

        # ── Enrollments ────────────────────────────────────────────
        enrollments    = Enrollment.objects.filter(student=student, is_active=True)
        total_enrolled = enrollments.count()
        completed      = enrollments.filter(completed=True).count()
        in_progress    = total_enrolled - completed

        # ── Course Progress ────────────────────────────────────────
        enrolled_courses = []
        for enrollment in enrollments.select_related("course")[:6]:
            course   = enrollment.course
            total_l  = course.total_lectures
            done_l   = LectureProgress.objects.filter(
                           enrollment=enrollment, is_completed=True
                       ).count()
            progress = round((done_l / total_l * 100), 1) if total_l > 0 else 0
            enrolled_courses.append({
                "course_id":    course.id,
                "course_title": course.title,
                "thumbnail":    request.build_absolute_uri(course.thumbnail.url)
                                if course.thumbnail else None,
                "instructor":   course.instructor.full_name,
                "progress":     progress,
                "completed":    enrollment.completed,
                "enrolled_at":  enrollment.enrolled_at,
            })

        # ── Recent Activity ────────────────────────────────────────
        recent_notifications = Notification.objects.filter(
            recipient=student
        ).values("title", "message", "created_at", "is_read")[:5]

        # ── Total learning time ────────────────────────────────────
        completed_lectures = LectureProgress.objects.filter(
            enrollment__student=student, is_completed=True
        ).select_related("lecture")
        total_minutes = sum(lp.lecture.duration for lp in completed_lectures)

        return Response({
            "student": {
                "name":       student.full_name,
                "username":   student.username,
                "email":      student.email,
                "joined":     student.date_joined,
            },
            "stats": {
                "total_enrolled":   total_enrolled,
                "completed_courses": completed,
                "in_progress":      in_progress,
                "total_learning_hours": round(total_minutes / 60, 1),
            },
            "enrolled_courses":      enrolled_courses,
            "recent_notifications":  list(recent_notifications),
        })


# ══════════════════════════════════════════════════════════════════════════════
# INSTRUCTOR DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
class InstructorDashboardView(APIView):
    """Complete dashboard for logged-in instructor."""
    permission_classes = [IsInstructor]

    def get(self, request):
        instructor = request.user
        courses    = Course.objects.filter(instructor=instructor)

        # ── Course Stats ───────────────────────────────────────────
        total_courses    = courses.count()
        published        = courses.filter(status="published").count()
        draft            = courses.filter(status="draft").count()

        # ── Student Stats ──────────────────────────────────────────
        total_students   = Enrollment.objects.filter(
                               course__instructor=instructor, is_active=True
                           ).values("student").distinct().count()

        # ── Earnings ───────────────────────────────────────────────
        earnings         = InstructorEarning.objects.filter(instructor=instructor)
        total_earned     = earnings.aggregate(total=Sum("earned_amount"))["total"] or 0

        # This month earnings
        this_month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0)
        month_earned     = earnings.filter(
                               created_at__gte=this_month_start
                           ).aggregate(total=Sum("earned_amount"))["total"] or 0

        # ── Reviews ────────────────────────────────────────────────
        reviews          = Review.objects.filter(course__instructor=instructor)
        total_reviews    = reviews.count()
        avg_rating       = reviews.aggregate(avg=Avg("rating"))["avg"] or 0

        # ── Per Course Stats ───────────────────────────────────────
        course_stats = []
        for course in courses[:6]:
            enrolled  = Enrollment.objects.filter(course=course, is_active=True).count()
            completed = Enrollment.objects.filter(course=course, completed=True).count()
            rating    = Review.objects.filter(course=course).aggregate(avg=Avg("rating"))["avg"] or 0
            course_stats.append({
                "course_id":       course.id,
                "course_title":    course.title,
                "status":          course.status,
                "total_students":  enrolled,
                "completed":       completed,
                "average_rating":  round(rating, 1),
                "price":           course.price,
                "is_free":         course.is_free,
            })

        # ── Recent Enrollments ─────────────────────────────────────
        recent_enrollments = Enrollment.objects.filter(
            course__instructor=instructor
        ).select_related("student", "course").order_by("-enrolled_at")[:5]

        recent_list = [{
            "student_name":  e.student.full_name,
            "course_title":  e.course.title,
            "enrolled_at":   e.enrolled_at,
        } for e in recent_enrollments]

        # ── Recent Reviews ─────────────────────────────────────────
        recent_reviews = reviews.select_related("student", "course").order_by("-created_at")[:5]
        reviews_list   = [{
            "student_name": r.student.full_name,
            "course_title": r.course.title,
            "rating":       r.rating,
            "comment":      r.comment,
            "created_at":   r.created_at,
        } for r in recent_reviews]

        return Response({
            "instructor": {
                "name":     instructor.full_name,
                "username": instructor.username,
                "email":    instructor.email,
            },
            "stats": {
                "total_courses":    total_courses,
                "published_courses": published,
                "draft_courses":    draft,
                "total_students":   total_students,
                "total_reviews":    total_reviews,
                "average_rating":   round(avg_rating, 1),
                "total_earned":     total_earned,
                "this_month_earned": month_earned,
            },
            "course_stats":        course_stats,
            "recent_enrollments":  recent_list,
            "recent_reviews":      reviews_list,
        })


# ══════════════════════════════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
class AdminDashboardView(APIView):
    """Complete dashboard for admin — full platform overview."""
    permission_classes = [IsAdmin]

    def get(self, request):

        # ── User Stats ─────────────────────────────────────────────
        total_users       = LMSUser.objects.count()
        total_students    = LMSUser.objects.filter(role="student").count()
        total_instructors = LMSUser.objects.filter(role="instructor").count()

        # New users this month
        this_month = timezone.now().replace(day=1, hour=0, minute=0, second=0)
        new_users_this_month = LMSUser.objects.filter(date_joined__gte=this_month).count()

        # ── Course Stats ───────────────────────────────────────────
        total_courses     = Course.objects.count()
        published_courses = Course.objects.filter(status="published").count()
        draft_courses     = Course.objects.filter(status="draft").count()

        # ── Enrollment Stats ───────────────────────────────────────
        total_enrollments  = Enrollment.objects.count()
        completed_courses  = Enrollment.objects.filter(completed=True).count()

        # ── Revenue Stats ──────────────────────────────────────────
        total_revenue      = Order.objects.filter(
                                 status="completed"
                             ).aggregate(total=Sum("final_price"))["total"] or 0
        platform_revenue   = InstructorEarning.objects.aggregate(
                                 total=Sum("platform_fee")
                             )["total"] or 0
        month_revenue      = Order.objects.filter(
                                 status="completed",
                                 completed_at__gte=this_month,
                             ).aggregate(total=Sum("final_price"))["total"] or 0

        # ── Review Stats ───────────────────────────────────────────
        total_reviews      = Review.objects.count()
        avg_platform_rating = Review.objects.aggregate(avg=Avg("rating"))["avg"] or 0

        # ── Top Courses ────────────────────────────────────────────
        top_courses = Course.objects.filter(status="published").annotate(
            enrollment_count=Count("enrollments")
        ).order_by("-enrollment_count")[:5]

        top_courses_list = [{
            "course_id":    c.id,
            "course_title": c.title,
            "instructor":   c.instructor.full_name,
            "enrollments":  c.enrollment_count,
            "rating":       c.average_rating,
            "price":        c.price,
        } for c in top_courses]

        # ── Top Instructors ────────────────────────────────────────
        top_instructors = LMSUser.objects.filter(role="instructor").annotate(
            student_count=Count("courses_taught__enrollments")
        ).order_by("-student_count")[:5]

        top_instructors_list = [{
            "instructor_name": i.full_name,
            "username":        i.username,
            "total_courses":   i.courses_taught.count(),
            "total_students":  i.student_count,
        } for i in top_instructors]

        # ── Recent Orders ──────────────────────────────────────────
        recent_orders = Order.objects.filter(
            status="completed"
        ).select_related("student", "course").order_by("-completed_at")[:5]

        recent_orders_list = [{
            "student_name":  o.student.full_name,
            "course_title":  o.course.title,
            "amount":        o.final_price,
            "completed_at":  o.completed_at,
        } for o in recent_orders]

        # ── Last 7 Days New Users ──────────────────────────────────
        week_ago    = timezone.now() - timedelta(days=7)
        weekly_users = LMSUser.objects.filter(
            date_joined__gte=week_ago
        ).count()

        return Response({
            "platform": "NexLoop EdTech LMS",
            "user_stats": {
                "total_users":          total_users,
                "total_students":       total_students,
                "total_instructors":    total_instructors,
                "new_users_this_month": new_users_this_month,
                "new_users_this_week":  weekly_users,
            },
            "course_stats": {
                "total_courses":     total_courses,
                "published_courses": published_courses,
                "draft_courses":     draft_courses,
                "total_enrollments": total_enrollments,
                "completed_courses": completed_courses,
                "total_reviews":     total_reviews,
                "avg_platform_rating": round(avg_platform_rating, 1),
            },
            "revenue_stats": {
                "total_revenue":    total_revenue,
                "platform_revenue": platform_revenue,
                "month_revenue":    month_revenue,
            },
            "top_courses":          top_courses_list,
            "top_instructors":      top_instructors_list,
            "recent_orders":        recent_orders_list,
        })

"""
utils.py — Helper functions to send notifications.

Usage from anywhere in your project:
    from lms_notifications.utils import send_notification, notify_new_enrollment

These functions create Notification objects in the database.
"""

from .models import Notification, NotificationPreference


def send_notification(recipient, notification_type, title, message, priority="medium", link=""):
    """
    Core function — creates a single notification in the database.
    Respects user's notification preferences.
    """
    # Get or create preference for this user
    pref, _ = NotificationPreference.objects.get_or_create(user=recipient)

    # Map notification_type to preference field
    pref_map = {
        "course_published":   pref.course_published,
        "course_updated":     pref.course_updated,
        "course_completed":   pref.course_completed,
        "new_enrollment":     pref.new_enrollment,
        "enrollment_cancel":  pref.enrollment_cancel,
        "new_lecture":        pref.new_lecture,
        "lecture_completed":  pref.lecture_completed,
        "new_review":         pref.new_review,
        "quiz_submitted":     pref.quiz_submitted,
        "quiz_passed":        pref.quiz_passed,
        "quiz_failed":        pref.quiz_failed,
        "certificate_issued": pref.certificate_issued,
        "system":             pref.system,
        "welcome":            True,  # always send welcome
    }

    # Check if user wants this notification
    if not pref_map.get(notification_type, True):
        return None  # user has disabled this notification type

    return Notification.objects.create(
        recipient         = recipient,
        notification_type = notification_type,
        title             = title,
        message           = message,
        priority          = priority,
        link              = link,
    )


# ── Ready-made notification senders ───────────────────────────────────────────

def notify_welcome(user):
    """Send welcome notification when user registers."""
    send_notification(
        recipient         = user,
        notification_type = "welcome",
        title             = "Welcome to NexLoop LMS! 🎉",
        message           = f"Hi {user.first_name}! Welcome to NexLoop EdTech. "
                            f"Start exploring our courses and begin your learning journey!",
        priority          = "high",
        link              = "/courses/",
    )


def notify_new_enrollment(student, course):
    """
    Notify:
    1. Student  → you enrolled successfully
    2. Instructor → someone enrolled in your course
    """
    # Notify student
    send_notification(
        recipient         = student,
        notification_type = "new_enrollment",
        title             = f"Enrolled in '{course.title}'! 🎓",
        message           = f"You have successfully enrolled in '{course.title}'. "
                            f"Start learning now!",
        priority          = "high",
        link              = f"/courses/{course.slug}/",
    )
    # Notify instructor
    send_notification(
        recipient         = course.instructor,
        notification_type = "new_enrollment",
        title             = "New Student Enrolled! 👨‍🎓",
        message           = f"{student.full_name} has enrolled in your course '{course.title}'.",
        priority          = "medium",
        link              = f"/instructor/courses/{course.id}/students/",
    )


def notify_course_published(course):
    """Notify instructor that their course is now live."""
    send_notification(
        recipient         = course.instructor,
        notification_type = "course_published",
        title             = "Your Course is Live! 🚀",
        message           = f"Your course '{course.title}' has been published successfully. "
                            f"Students can now find and enroll in it!",
        priority          = "high",
        link              = f"/courses/{course.slug}/",
    )


def notify_new_lecture(course, lecture):
    """Notify all enrolled students when a new lecture is added."""
    from lms_courses.models import Enrollment
    enrollments = Enrollment.objects.filter(course=course, is_active=True)
    for enrollment in enrollments:
        send_notification(
            recipient         = enrollment.student,
            notification_type = "new_lecture",
            title             = f"New Lecture Added! 📚",
            message           = f"A new lecture '{lecture.title}' has been added "
                                f"to '{course.title}'. Go check it out!",
            priority          = "medium",
            link              = f"/courses/{course.slug}/",
        )


def notify_course_completed(student, course):
    """Notify student when they complete a course."""
    send_notification(
        recipient         = student,
        notification_type = "course_completed",
        title             = "Course Completed! 🏆",
        message           = f"Congratulations {student.first_name}! "
                            f"You have successfully completed '{course.title}'. "
                            f"Your certificate is ready!",
        priority          = "high",
        link              = f"/certificates/",
    )


def notify_new_review(review):
    """Notify instructor when a student leaves a review."""
    send_notification(
        recipient         = review.course.instructor,
        notification_type = "new_review",
        title             = f"New {review.rating}⭐ Review Received!",
        message           = f"{review.student.full_name} left a {review.rating}-star review "
                            f"on your course '{review.course.title}': \"{review.comment[:100]}\"",
        priority          = "medium",
        link              = f"/instructor/courses/{review.course.id}/reviews/",
    )


def notify_quiz_result(student, quiz_title, passed, score):
    """Notify student about their quiz result."""
    if passed:
        send_notification(
            recipient         = student,
            notification_type = "quiz_passed",
            title             = f"Quiz Passed! 🎉",
            message           = f"You passed '{quiz_title}' with a score of {score}%. "
                                f"Great job!",
            priority          = "high",
        )
    else:
        send_notification(
            recipient         = student,
            notification_type = "quiz_failed",
            title             = f"Quiz Not Passed 😔",
            message           = f"You scored {score}% on '{quiz_title}'. "
                                f"Don't give up — review the material and try again!",
            priority          = "medium",
        )


def notify_certificate_issued(student, course):
    """Notify student when certificate is issued."""
    send_notification(
        recipient         = student,
        notification_type = "certificate_issued",
        title             = "Certificate Issued! 🏅",
        message           = f"Your certificate for '{course.title}' is ready. "
                            f"Download it now and share your achievement!",
        priority          = "high",
        link              = f"/certificates/",
    )


def notify_enrollment_cancelled(student, course):
    """Notify student when enrollment is cancelled."""
    send_notification(
        recipient         = student,
        notification_type = "enrollment_cancel",
        title             = "Enrollment Cancelled",
        message           = f"Your enrollment in '{course.title}' has been cancelled.",
        priority          = "medium",
    )

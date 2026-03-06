from django.db import models
from lms_auth.models import LMSUser


# ── Notification ───────────────────────────────────────────────────────────────
class Notification(models.Model):

    class NotificationType(models.TextChoices):
        # Course related
        COURSE_PUBLISHED   = "course_published",   "New Course Published"
        COURSE_UPDATED     = "course_updated",     "Course Updated"
        COURSE_COMPLETED   = "course_completed",   "Course Completed"

        # Enrollment related
        NEW_ENROLLMENT     = "new_enrollment",     "New Enrollment"
        ENROLLMENT_CANCEL  = "enrollment_cancel",  "Enrollment Cancelled"

        # Lecture related
        NEW_LECTURE        = "new_lecture",        "New Lecture Added"
        LECTURE_COMPLETED  = "lecture_completed",  "Lecture Completed"

        # Review related
        NEW_REVIEW         = "new_review",         "New Review Received"

        # Quiz related
        QUIZ_SUBMITTED     = "quiz_submitted",     "Quiz Submitted"
        QUIZ_PASSED        = "quiz_passed",        "Quiz Passed"
        QUIZ_FAILED        = "quiz_failed",        "Quiz Failed"

        # Certificate related
        CERTIFICATE_ISSUED = "certificate_issued", "Certificate Issued"

        # System
        SYSTEM             = "system",             "System Notification"
        WELCOME            = "welcome",            "Welcome"

    class Priority(models.TextChoices):
        LOW    = "low",    "Low"
        MEDIUM = "medium", "Medium"
        HIGH   = "high",   "High"

    # ── Core fields ────────────────────────────────────────────────
    recipient         = models.ForeignKey(
                            LMSUser,
                            on_delete=models.CASCADE,
                            related_name="notifications",
                        )
    notification_type = models.CharField(
                            max_length=50,
                            choices=NotificationType.choices,
                            default=NotificationType.SYSTEM,
                        )
    title             = models.CharField(max_length=200)
    message           = models.TextField()
    priority          = models.CharField(
                            max_length=10,
                            choices=Priority.choices,
                            default=Priority.MEDIUM,
                        )

    # ── Status ─────────────────────────────────────────────────────
    is_read    = models.BooleanField(default=False)
    read_at    = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ── Optional link (redirect user on click) ─────────────────────
    link       = models.CharField(max_length=300, blank=True)   # e.g. /courses/python-basics/

    class Meta:
        db_table            = "lms_notification"
        verbose_name        = "Notification"
        verbose_name_plural = "Notifications"
        ordering            = ["-created_at"]

    def __str__(self):
        return f"{self.recipient.username} → {self.title}"

    def mark_as_read(self):
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])


# ── Notification Preference ────────────────────────────────────────────────────
class NotificationPreference(models.Model):
    """Each user can control which notifications they want to receive."""

    user = models.OneToOneField(
               LMSUser,
               on_delete=models.CASCADE,
               related_name="notification_preferences",
           )

    # Course notifications
    course_published  = models.BooleanField(default=True)
    course_updated    = models.BooleanField(default=True)
    course_completed  = models.BooleanField(default=True)

    # Enrollment notifications
    new_enrollment    = models.BooleanField(default=True)
    enrollment_cancel = models.BooleanField(default=True)

    # Lecture notifications
    new_lecture       = models.BooleanField(default=True)
    lecture_completed = models.BooleanField(default=True)

    # Review notifications
    new_review        = models.BooleanField(default=True)

    # Quiz notifications
    quiz_submitted    = models.BooleanField(default=True)
    quiz_passed       = models.BooleanField(default=True)
    quiz_failed       = models.BooleanField(default=True)

    # Certificate notifications
    certificate_issued = models.BooleanField(default=True)

    # System notifications (always on)
    system            = models.BooleanField(default=True)

    class Meta:
        db_table     = "lms_notification_preference"
        verbose_name = "Notification Preference"

    def __str__(self):
        return f"{self.user.username}'s Preferences"

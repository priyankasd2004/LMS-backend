from rest_framework import serializers
from .models import Notification, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Notification
        fields = [
            "id", "notification_type", "title", "message",
            "priority", "is_read", "read_at", "link", "created_at",
        ]
        read_only_fields = ["created_at", "read_at"]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model  = NotificationPreference
        fields = [
            "course_published", "course_updated", "course_completed",
            "new_enrollment",   "enrollment_cancel",
            "new_lecture",      "lecture_completed",
            "new_review",
            "quiz_submitted",   "quiz_passed", "quiz_failed",
            "certificate_issued", "system",
        ]

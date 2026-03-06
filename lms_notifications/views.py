from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification, NotificationPreference
from .serializers import NotificationSerializer, NotificationPreferenceSerializer


# ── List all notifications ─────────────────────────────────────────────────────
class NotificationListView(generics.ListAPIView):
    """Get all notifications for logged-in user."""
    serializer_class   = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Notification.objects.filter(recipient=self.request.user)

        # filter by read/unread
        is_read = self.request.query_params.get("is_read")
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == "true")

        # filter by type
        ntype = self.request.query_params.get("type")
        if ntype:
            queryset = queryset.filter(notification_type=ntype)

        return queryset


# ── Unread count ───────────────────────────────────────────────────────────────
class UnreadCountView(APIView):
    """Get count of unread notifications — for bell icon badge."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).count()
        return Response({"unread_count": count})


# ── Mark single notification as read ──────────────────────────────────────────
class MarkReadView(APIView):
    """Mark a single notification as read."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            notification = Notification.objects.get(pk=pk, recipient=request.user)
        except Notification.DoesNotExist:
            return Response({"error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)

        notification.mark_as_read()
        return Response({"message": "Notification marked as read."})


# ── Mark ALL notifications as read ────────────────────────────────────────────
class MarkAllReadView(APIView):
    """Mark all unread notifications as read."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        from django.utils import timezone
        updated = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).update(is_read=True, read_at=timezone.now())
        return Response({"message": f"{updated} notifications marked as read."})


# ── Delete single notification ─────────────────────────────────────────────────
class DeleteNotificationView(APIView):
    """Delete a single notification."""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            notification = Notification.objects.get(pk=pk, recipient=request.user)
        except Notification.DoesNotExist:
            return Response({"error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)

        notification.delete()
        return Response({"message": "Notification deleted."})


# ── Delete ALL notifications ───────────────────────────────────────────────────
class DeleteAllNotificationsView(APIView):
    """Delete all notifications for logged-in user."""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        deleted, _ = Notification.objects.filter(recipient=request.user).delete()
        return Response({"message": f"{deleted} notifications deleted."})


# ── Notification Preferences ───────────────────────────────────────────────────
class NotificationPreferenceView(generics.RetrieveUpdateAPIView):
    """View and update notification preferences."""
    serializer_class   = NotificationPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        pref, _ = NotificationPreference.objects.get_or_create(user=self.request.user)
        return pref

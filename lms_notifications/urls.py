from django.urls import path
from .views import (
    NotificationListView,
    UnreadCountView,
    MarkReadView,
    MarkAllReadView,
    DeleteNotificationView,
    DeleteAllNotificationsView,
    NotificationPreferenceView,
)

urlpatterns = [
    # List & count
    path("",                        NotificationListView.as_view(),        name="notification-list"),
    path("unread-count/",           UnreadCountView.as_view(),             name="notification-unread-count"),

    # Mark as read
    path("<int:pk>/read/",          MarkReadView.as_view(),                name="notification-mark-read"),
    path("mark-all-read/",          MarkAllReadView.as_view(),             name="notification-mark-all-read"),

    # Delete
    path("<int:pk>/delete/",        DeleteNotificationView.as_view(),      name="notification-delete"),
    path("delete-all/",             DeleteAllNotificationsView.as_view(),  name="notification-delete-all"),

    # Preferences
    path("preferences/",            NotificationPreferenceView.as_view(),  name="notification-preferences"),
]

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ChangePasswordView,
    LoginView,
    LogoutView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    UserProfileView,
    VerifyEmailView,
)

urlpatterns = [
    # Auth
    path("register/",       RegisterView.as_view(),       name="auth-register"),
    path("login/",          LoginView.as_view(),           name="auth-login"),
    path("logout/",         LogoutView.as_view(),          name="auth-logout"),
    path("token/refresh/",  TokenRefreshView.as_view(),    name="token-refresh"),

    # Profile
    path("profile/",        UserProfileView.as_view(),     name="auth-profile"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),

    # Email verification
    path("verify-email/<str:token>/", VerifyEmailView.as_view(), name="auth-verify-email"),

    # Password reset
    path("password-reset/",          PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path("password-reset/confirm/",  PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),
]

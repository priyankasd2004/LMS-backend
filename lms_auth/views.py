import secrets
from datetime import timedelta

from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import EmailVerificationToken, LMSUser, PasswordResetToken
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)


def get_tokens_for_user(user):
    """Return JWT access + refresh tokens for a given user."""
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access":  str(refresh.access_token),
    }


# ── Register ───────────────────────────────────────────────────────────────────
class RegisterView(generics.CreateAPIView):
    queryset         = LMSUser.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Create email verification token (expires in 24 h)
        token_value = secrets.token_urlsafe(48)
        EmailVerificationToken.objects.create(
            user=user,
            token=token_value,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        # TODO: send verification email with token_value

        tokens = get_tokens_for_user(user)
        return Response(
            {
                "message": "Registration successful. Please verify your email.",
                "user":    UserProfileSerializer(user).data,
                "tokens":  tokens,
            },
            status=status.HTTP_201_CREATED,
        )


# ── Login ──────────────────────────────────────────────────────────────────────
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        tokens = get_tokens_for_user(user)
        return Response(
            {
                "message": "Login successful.",
                "user":    UserProfileSerializer(user).data,
                "tokens":  tokens,
            }
        )


# ── Logout ─────────────────────────────────────────────────────────────────────
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Logged out successfully."})
        except Exception:
            return Response(
                {"error": "Invalid or missing refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )


# ── User profile ───────────────────────────────────────────────────────────────
class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class   = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ── Change password ────────────────────────────────────────────────────────────
class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Password changed successfully."})


# ── Email verification ─────────────────────────────────────────────────────────
class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        try:
            vtoken = EmailVerificationToken.objects.get(token=token)
        except EmailVerificationToken.DoesNotExist:
            return Response(
                {"error": "Invalid verification link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if vtoken.is_expired():
            return Response(
                {"error": "Verification link has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        vtoken.user.email_verified = True
        vtoken.user.save(update_fields=["email_verified"])
        vtoken.delete()
        return Response({"message": "Email verified successfully."})


# ── Password reset – request ───────────────────────────────────────────────────
class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = LMSUser.objects.get(email=serializer.validated_data["email"])
        token_value = secrets.token_urlsafe(48)
        PasswordResetToken.objects.create(
            user=user,
            token=token_value,
            expires_at=timezone.now() + timedelta(hours=1),
        )
        # TODO: send password-reset email with token_value

        return Response(
            {"message": "Password reset link sent to your email."}
        )


# ── Password reset – confirm ───────────────────────────────────────────────────
class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            reset_token = PasswordResetToken.objects.get(
                token=serializer.validated_data["token"],
                is_used=False,
            )
        except PasswordResetToken.DoesNotExist:
            return Response(
                {"error": "Invalid or already-used token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if reset_token.is_expired():
            return Response(
                {"error": "Reset link has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reset_token.user.set_password(serializer.validated_data["new_password"])
        reset_token.user.save()
        reset_token.is_used = True
        reset_token.save(update_fields=["is_used"])

        return Response({"message": "Password reset successfully."})

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import LMSUser


# ── Register ───────────────────────────────────────────────────────────────────
class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(
                    write_only=True,
                    required=True,
                    validators=[validate_password],
                    style={"input_type": "password"},
                )
    password2 = serializers.CharField(
                    write_only=True,
                    required=True,
                    label="Confirm password",
                    style={"input_type": "password"},
                )

    class Meta:
        model  = LMSUser
        fields = [
            "username", "email", "first_name", "last_name",
            "role", "phone_number", "date_of_birth", "institution",
            "password", "password2",
        ]
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name":  {"required": True},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        return LMSUser.objects.create_user(**validated_data)


# ── Login ──────────────────────────────────────────────────────────────────────
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(style={"input_type": "password"}, write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            username=attrs["username"],
            password=attrs["password"],
        )
        if not user:
            raise serializers.ValidationError("Invalid username or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        attrs["user"] = user
        return attrs


# ── User profile (read) ────────────────────────────────────────────────────────
class UserProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model  = LMSUser
        fields = [
            "id", "username", "email", "first_name", "last_name", "full_name",
            "role", "bio", "profile_pic", "phone_number",
            "date_of_birth", "institution",
            "email_verified", "date_joined", "last_login",
        ]
        read_only_fields = ["id", "email_verified", "date_joined", "last_login"]


# ── Change password ────────────────────────────────────────────────────────────
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(
                       write_only=True,
                       style={"input_type": "password"},
                   )
    new_password  = serializers.CharField(
                       write_only=True,
                       validators=[validate_password],
                       style={"input_type": "password"},
                   )
    new_password2 = serializers.CharField(
                       write_only=True,
                       label="Confirm new password",
                       style={"input_type": "password"},
                   )

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password2"]:
            raise serializers.ValidationError({"new_password": "Passwords do not match."})
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save()
        return user


# ── Password reset (request) ───────────────────────────────────────────────────
class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not LMSUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("No user found with this email.")
        return value


# ── Password reset (confirm) ───────────────────────────────────────────────────
class PasswordResetConfirmSerializer(serializers.Serializer):
    token        = serializers.CharField()
    new_password  = serializers.CharField(
                       write_only=True,
                       validators=[validate_password],
                       style={"input_type": "password"},
                   )
    new_password2 = serializers.CharField(
                       write_only=True,
                       style={"input_type": "password"},
                   )

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password2"]:
            raise serializers.ValidationError({"new_password": "Passwords do not match."})
        return attrs

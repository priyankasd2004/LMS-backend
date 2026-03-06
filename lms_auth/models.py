from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class LMSUserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not username:
            raise ValueError("Username is required")
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", LMSUser.Role.ADMIN)
        return self.create_user(username, email, password, **extra_fields)


class LMSUser(AbstractBaseUser, PermissionsMixin):

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        INSTRUCTOR = "instructor", "Instructor"
        ADMIN = "admin", "Admin"

    # ── Core identity ──────────────────────────────────────────────
    username      = models.CharField(max_length=50, unique=True)
    email         = models.EmailField(unique=True)
    first_name    = models.CharField(max_length=50)
    last_name     = models.CharField(max_length=50)

    # ── LMS-specific fields ────────────────────────────────────────
    role          = models.CharField(
                        max_length=20,
                        choices=Role.choices,
                        default=Role.STUDENT,
                    )
    bio           = models.TextField(blank=True)
    profile_pic   = models.ImageField(
                        upload_to="profile_pics/",
                        blank=True,
                        null=True,
                    )
    phone_number  = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    institution   = models.CharField(max_length=100, blank=True)   # school / company

    # ── Status & timestamps ────────────────────────────────────────
    is_active      = models.BooleanField(default=True)
    is_staff       = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    date_joined    = models.DateTimeField(default=timezone.now)
    last_login     = models.DateTimeField(blank=True, null=True)

    objects = LMSUserManager()

    USERNAME_FIELD  = "username"
    REQUIRED_FIELDS = ["email", "first_name", "last_name"]

    class Meta:
        db_table    = "lms_user"
        verbose_name        = "LMS User"
        verbose_name_plural = "LMS Users"
        ordering = ["-date_joined"]

    # ── Helpers ────────────────────────────────────────────────────
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_instructor(self):
        return self.role == self.Role.INSTRUCTOR

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN


# ── Email verification token ───────────────────────────────────────────────────
class EmailVerificationToken(models.Model):
    user       = models.OneToOneField(
                     LMSUser,
                     on_delete=models.CASCADE,
                     related_name="verification_token",
                 )
    token      = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"Token for {self.user.username}"


# ── Password reset token ───────────────────────────────────────────────────────
class PasswordResetToken(models.Model):
    user       = models.ForeignKey(
                     LMSUser,
                     on_delete=models.CASCADE,
                     related_name="reset_tokens",
                 )
    token      = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used    = models.BooleanField(default=False)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"Reset token for {self.user.username}"

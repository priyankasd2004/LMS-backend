from django.db import models
from django.utils import timezone
from lms_auth.models import LMSUser


# ── Category ───────────────────────────────────────────────────────────────────
class Category(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon        = models.ImageField(upload_to="category_icons/", blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table        = "lms_category"
        verbose_name    = "Category"
        verbose_name_plural = "Categories"
        ordering        = ["name"]

    def __str__(self):
        return self.name


# ── Course ─────────────────────────────────────────────────────────────────────
class Course(models.Model):

    class Level(models.TextChoices):
        BEGINNER     = "beginner",     "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED     = "advanced",     "Advanced"

    class Status(models.TextChoices):
        DRAFT     = "draft",     "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED  = "archived",  "Archived"

    # ── Basic info ─────────────────────────────────────────────────
    title        = models.CharField(max_length=200)
    slug         = models.SlugField(max_length=200, unique=True)
    description  = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    thumbnail    = models.ImageField(upload_to="course_thumbnails/", blank=True, null=True)
    preview_video = models.URLField(blank=True)          # YouTube/Vimeo link

    # ── Relations ──────────────────────────────────────────────────
    instructor   = models.ForeignKey(
                       LMSUser,
                       on_delete=models.CASCADE,
                       related_name="courses_taught",
                       limit_choices_to={"role": "instructor"},
                   )
    category     = models.ForeignKey(
                       Category,
                       on_delete=models.SET_NULL,
                       null=True,
                       blank=True,
                       related_name="courses",
                   )

    # ── Course details ─────────────────────────────────────────────
    level        = models.CharField(
                       max_length=20,
                       choices=Level.choices,
                       default=Level.BEGINNER,
                   )
    status       = models.CharField(
                       max_length=20,
                       choices=Status.choices,
                       default=Status.DRAFT,
                   )
    language     = models.CharField(max_length=50, default="English")
    price        = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    is_free      = models.BooleanField(default=False)
    duration     = models.PositiveIntegerField(default=0, help_text="Total duration in minutes")

    # ── What students will learn ───────────────────────────────────
    what_you_learn   = models.TextField(blank=True, help_text="Comma separated learning points")
    requirements     = models.TextField(blank=True, help_text="Prerequisites for the course")
    target_audience  = models.TextField(blank=True)

    # ── Timestamps ─────────────────────────────────────────────────
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table    = "lms_course"
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        ordering    = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def total_lectures(self):
        return Lecture.objects.filter(section__course=self).count()

    @property
    def total_enrolled(self):
        return self.enrollments.filter(is_active=True).count()

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0.0

    def publish(self):
        self.status = self.Status.PUBLISHED
        self.published_at = timezone.now()
        self.save()


# ── Section (Chapter) ──────────────────────────────────────────────────────────
class Section(models.Model):
    course      = models.ForeignKey(
                      Course,
                      on_delete=models.CASCADE,
                      related_name="sections",
                  )
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order       = models.PositiveIntegerField(default=0)   # section order in course
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "lms_section"
        ordering = ["order"]
        verbose_name = "Section"
        verbose_name_plural = "Sections"

    def __str__(self):
        return f"{self.course.title} → {self.title}"

    @property
    def total_lectures(self):
        return self.lectures.count()

    @property
    def total_duration(self):
        return sum(l.duration for l in self.lectures.all())


# ── Lecture ────────────────────────────────────────────────────────────────────
class Lecture(models.Model):

    class LectureType(models.TextChoices):
        VIDEO    = "video",    "Video"
        ARTICLE  = "article",  "Article"
        QUIZ     = "quiz",     "Quiz"
        DOCUMENT = "document", "Document"

    section      = models.ForeignKey(
                       Section,
                       on_delete=models.CASCADE,
                       related_name="lectures",
                   )
    title        = models.CharField(max_length=200)
    lecture_type = models.CharField(
                       max_length=20,
                       choices=LectureType.choices,
                       default=LectureType.VIDEO,
                   )
    video_url    = models.URLField(blank=True)              # YouTube/Vimeo/S3 link
    content      = models.TextField(blank=True)             # for article type
    document     = models.FileField(
                       upload_to="lecture_docs/",
                       blank=True,
                       null=True,
                   )
    duration     = models.PositiveIntegerField(default=0, help_text="Duration in minutes")
    order        = models.PositiveIntegerField(default=0)   # lecture order in section
    is_preview   = models.BooleanField(default=False)       # free preview lecture
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "lms_lecture"
        ordering = ["order"]
        verbose_name = "Lecture"
        verbose_name_plural = "Lectures"

    def __str__(self):
        return f"{self.section.title} → {self.title}"


# ── Enrollment ─────────────────────────────────────────────────────────────────
class Enrollment(models.Model):
    student     = models.ForeignKey(
                      LMSUser,
                      on_delete=models.CASCADE,
                      related_name="enrollments",
                      limit_choices_to={"role": "student"},
                  )
    course      = models.ForeignKey(
                      Course,
                      on_delete=models.CASCADE,
                      related_name="enrollments",
                  )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active   = models.BooleanField(default=True)
    completed   = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = "lms_enrollment"
        unique_together = ("student", "course")   # one enrollment per student per course
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"

    @property
    def progress_percentage(self):
        total = self.course.total_lectures
        if total == 0:
            return 0
        completed = LectureProgress.objects.filter(
            enrollment=self,
            is_completed=True,
        ).count()
        return round((completed / total) * 100, 1)


# ── Lecture Progress ───────────────────────────────────────────────────────────
class LectureProgress(models.Model):
    enrollment   = models.ForeignKey(
                       Enrollment,
                       on_delete=models.CASCADE,
                       related_name="lecture_progress",
                   )
    lecture      = models.ForeignKey(
                       Lecture,
                       on_delete=models.CASCADE,
                       related_name="progress",
                   )
    is_completed = models.BooleanField(default=False)
    watched_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table      = "lms_lecture_progress"
        unique_together = ("enrollment", "lecture")
        verbose_name  = "Lecture Progress"

    def __str__(self):
        return f"{self.enrollment.student.username} → {self.lecture.title}"


# ── Review ─────────────────────────────────────────────────────────────────────
class Review(models.Model):
    student   = models.ForeignKey(
                    LMSUser,
                    on_delete=models.CASCADE,
                    related_name="reviews",
                )
    course    = models.ForeignKey(
                    Course,
                    on_delete=models.CASCADE,
                    related_name="reviews",
                )
    rating    = models.PositiveSmallIntegerField(
                    choices=[(i, i) for i in range(1, 6)],  # 1 to 5 stars
                )
    comment   = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table      = "lms_review"
        unique_together = ("student", "course")   # one review per student per course
        verbose_name  = "Review"
        verbose_name_plural = "Reviews"
        ordering      = ["-created_at"]

    def __str__(self):
        return f"{self.student.username} → {self.course.title} ({self.rating}⭐)"

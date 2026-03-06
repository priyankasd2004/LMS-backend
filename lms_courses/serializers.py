from rest_framework import serializers
from .models import Category, Course, Section, Lecture, Enrollment, LectureProgress, Review


# ── Category ───────────────────────────────────────────────────────────────────
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = ["id", "name", "description", "icon"]


# ── Lecture ────────────────────────────────────────────────────────────────────
class LectureSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Lecture
        fields = [
            "id", "title", "lecture_type", "video_url",
            "content", "document", "duration", "order", "is_preview",
        ]


# ── Section ────────────────────────────────────────────────────────────────────
class SectionSerializer(serializers.ModelSerializer):
    lectures       = LectureSerializer(many=True, read_only=True)
    total_lectures = serializers.ReadOnlyField()
    total_duration = serializers.ReadOnlyField()

    class Meta:
        model  = Section
        fields = ["id", "title", "description", "order", "total_lectures", "total_duration", "lectures"]


# ── Course List (brief) ────────────────────────────────────────────────────────
class CourseListSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(source="instructor.full_name", read_only=True)
    category_name   = serializers.CharField(source="category.name", read_only=True)
    average_rating  = serializers.ReadOnlyField()
    total_enrolled  = serializers.ReadOnlyField()
    total_lectures  = serializers.ReadOnlyField()

    class Meta:
        model  = Course
        fields = [
            "id", "title", "slug", "short_description", "thumbnail",
            "instructor_name", "category_name", "level", "price",
            "is_free", "duration", "average_rating",
            "total_enrolled", "total_lectures", "status",
        ]


# ── Course Detail (full) ───────────────────────────────────────────────────────
class CourseDetailSerializer(serializers.ModelSerializer):
    instructor_name  = serializers.CharField(source="instructor.full_name", read_only=True)
    category_name    = serializers.CharField(source="category.name", read_only=True)
    sections         = SectionSerializer(many=True, read_only=True)
    average_rating   = serializers.ReadOnlyField()
    total_enrolled   = serializers.ReadOnlyField()
    total_lectures   = serializers.ReadOnlyField()

    class Meta:
        model  = Course
        fields = [
            "id", "title", "slug", "description", "short_description",
            "thumbnail", "preview_video", "instructor_name", "category_name",
            "level", "status", "language", "price", "is_free", "duration",
            "what_you_learn", "requirements", "target_audience",
            "average_rating", "total_enrolled", "total_lectures",
            "created_at", "published_at", "sections",
        ]


# ── Course Create/Update ───────────────────────────────────────────────────────
class CourseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Course
        fields = [
            "title", "slug", "description", "short_description",
            "thumbnail", "preview_video", "category", "level",
            "language", "price", "is_free", "duration",
            "what_you_learn", "requirements", "target_audience",
        ]

    def create(self, validated_data):
        # automatically assign logged-in instructor
        validated_data["instructor"] = self.context["request"].user
        return super().create(validated_data)


# ── Enrollment ─────────────────────────────────────────────────────────────────
class EnrollmentSerializer(serializers.ModelSerializer):
    course_title      = serializers.CharField(source="course.title", read_only=True)
    course_thumbnail  = serializers.ImageField(source="course.thumbnail", read_only=True)
    progress_percentage = serializers.ReadOnlyField()

    class Meta:
        model  = Enrollment
        fields = [
            "id", "course", "course_title", "course_thumbnail",
            "enrolled_at", "is_active", "completed",
            "completed_at", "progress_percentage",
        ]
        read_only_fields = ["enrolled_at", "completed", "completed_at"]


# ── Lecture Progress ───────────────────────────────────────────────────────────
class LectureProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model  = LectureProgress
        fields = ["id", "lecture", "is_completed", "watched_at"]
        read_only_fields = ["watched_at"]


# ── Review ─────────────────────────────────────────────────────────────────────
class ReviewSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)

    class Meta:
        model  = Review
        fields = ["id", "student_name", "rating", "comment", "created_at"]
        read_only_fields = ["created_at"]

    def create(self, validated_data):
        validated_data["student"] = self.context["request"].user
        return super().create(validated_data)

from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Course, Enrollment, Lecture, LectureProgress, Review, Section
from .serializers import (
    CategorySerializer,
    CourseCreateSerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    EnrollmentSerializer,
    LectureProgressSerializer,
    LectureSerializer,
    ReviewSerializer,
    SectionSerializer,
)


# ── Custom Permissions ─────────────────────────────────────────────────────────
class IsInstructor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "instructor"


class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


# ── Category ───────────────────────────────────────────────────────────────────
class CategoryListView(generics.ListAPIView):
    """List all categories — public"""
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [permissions.AllowAny]


# ── Course ─────────────────────────────────────────────────────────────────────
class CourseListView(generics.ListAPIView):
    """List all published courses — public"""
    serializer_class   = CourseListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Course.objects.filter(status="published")
        # filter by category
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__name__icontains=category)
        # filter by level
        level = self.request.query_params.get("level")
        if level:
            queryset = queryset.filter(level=level)
        # search by title
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset


class CourseDetailView(generics.RetrieveAPIView):
    """Get full details of a single course — public"""
    queryset           = Course.objects.filter(status="published")
    serializer_class   = CourseDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field       = "slug"


class CourseCreateView(generics.CreateAPIView):
    """Create a new course — instructor only"""
    serializer_class   = CourseCreateSerializer
    permission_classes = [IsInstructor]


class CourseUpdateView(generics.RetrieveUpdateDestroyAPIView):
    """Update or delete a course — instructor only (own courses)"""
    serializer_class   = CourseCreateSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)


class InstructorCoursesView(generics.ListAPIView):
    """List all courses by logged-in instructor"""
    serializer_class   = CourseListSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)


class PublishCourseView(APIView):
    """Publish a draft course — instructor only"""
    permission_classes = [IsInstructor]

    def post(self, request, pk):
        try:
            course = Course.objects.get(pk=pk, instructor=request.user)
        except Course.DoesNotExist:
            return Response({"error": "Course not found."}, status=status.HTTP_404_NOT_FOUND)

        course.publish()
        return Response({"message": f"'{course.title}' published successfully."})


# ── Section ────────────────────────────────────────────────────────────────────
class SectionListCreateView(generics.ListCreateAPIView):
    """List and create sections for a course — instructor only"""
    serializer_class   = SectionSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        return Section.objects.filter(course__id=self.kwargs["course_id"],
                                      course__instructor=self.request.user)

    def perform_create(self, serializer):
        course = Course.objects.get(pk=self.kwargs["course_id"], instructor=self.request.user)
        serializer.save(course=course)


# ── Lecture ────────────────────────────────────────────────────────────────────
class LectureListCreateView(generics.ListCreateAPIView):
    """List and create lectures for a section — instructor only"""
    serializer_class   = LectureSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        return Lecture.objects.filter(section__id=self.kwargs["section_id"])

    def perform_create(self, serializer):
        section = Section.objects.get(pk=self.kwargs["section_id"])
        serializer.save(section=section)


# ── Enrollment ─────────────────────────────────────────────────────────────────
class EnrollCourseView(APIView):
    """Enroll a student in a course"""
    permission_classes = [IsStudent]

    def post(self, request, course_id):
        try:
            course = Course.objects.get(pk=course_id, status="published")
        except Course.DoesNotExist:
            return Response({"error": "Course not found."}, status=status.HTTP_404_NOT_FOUND)

        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
        )
        if not created:
            return Response({"message": "Already enrolled in this course."})

        return Response(
            {"message": f"Successfully enrolled in '{course.title}'!"},
            status=status.HTTP_201_CREATED,
        )


class MyEnrollmentsView(generics.ListAPIView):
    """List all courses a student is enrolled in"""
    serializer_class   = EnrollmentSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user, is_active=True)


# ── Lecture Progress ───────────────────────────────────────────────────────────
class MarkLectureCompleteView(APIView):
    """Mark a lecture as completed"""
    permission_classes = [IsStudent]

    def post(self, request, lecture_id):
        try:
            lecture    = Lecture.objects.get(pk=lecture_id)
            enrollment = Enrollment.objects.get(
                student=request.user,
                course=lecture.section.course,
            )
        except (Lecture.DoesNotExist, Enrollment.DoesNotExist):
            return Response({"error": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        progress, _ = LectureProgress.objects.get_or_create(
            enrollment=enrollment,
            lecture=lecture,
        )
        progress.is_completed = True
        progress.save()

        # check if entire course is completed
        if enrollment.progress_percentage == 100:
            enrollment.completed    = True
            enrollment.completed_at = timezone.now()
            enrollment.save()
            return Response({"message": "Lecture completed! 🎉 Course finished!"})

        return Response({
            "message":  "Lecture marked as completed.",
            "progress": f"{enrollment.progress_percentage}%",
        })


# ── Review ─────────────────────────────────────────────────────────────────────
class CourseReviewListView(generics.ListAPIView):
    """List all reviews for a course — public"""
    serializer_class   = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Review.objects.filter(course__id=self.kwargs["course_id"])


class AddReviewView(generics.CreateAPIView):
    """Add a review to a course — enrolled students only"""
    serializer_class   = ReviewSerializer
    permission_classes = [IsStudent]

    def perform_create(self, serializer):
        course = Course.objects.get(pk=self.kwargs["course_id"])
        serializer.save(student=self.request.user, course=course)

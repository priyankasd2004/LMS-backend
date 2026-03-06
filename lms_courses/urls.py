from django.urls import path
from .views import (
    CategoryListView,
    CourseListView,
    CourseDetailView,
    CourseCreateView,
    CourseUpdateView,
    InstructorCoursesView,
    PublishCourseView,
    SectionListCreateView,
    LectureListCreateView,
    EnrollCourseView,
    MyEnrollmentsView,
    MarkLectureCompleteView,
    CourseReviewListView,
    AddReviewView,
)

urlpatterns = [

    # ── Categories ─────────────────────────────────────────────────
    path("categories/",                     CategoryListView.as_view(),         name="category-list"),

    # ── Courses (public) ───────────────────────────────────────────
    path("",                                CourseListView.as_view(),            name="course-list"),
    path("<slug:slug>/",                    CourseDetailView.as_view(),          name="course-detail"),

    # ── Courses (instructor) ───────────────────────────────────────
    path("create/",                         CourseCreateView.as_view(),          name="course-create"),
    path("<int:pk>/edit/",                  CourseUpdateView.as_view(),          name="course-update"),
    path("<int:pk>/publish/",              PublishCourseView.as_view(),          name="course-publish"),
    path("my-courses/",                     InstructorCoursesView.as_view(),     name="instructor-courses"),

    # ── Sections ───────────────────────────────────────────────────
    path("<int:course_id>/sections/",       SectionListCreateView.as_view(),     name="section-list-create"),

    # ── Lectures ───────────────────────────────────────────────────
    path("sections/<int:section_id>/lectures/", LectureListCreateView.as_view(), name="lecture-list-create"),

    # ── Enrollment ─────────────────────────────────────────────────
    path("<int:course_id>/enroll/",         EnrollCourseView.as_view(),          name="course-enroll"),
    path("my-enrollments/",                 MyEnrollmentsView.as_view(),         name="my-enrollments"),

    # ── Progress ───────────────────────────────────────────────────
    path("lectures/<int:lecture_id>/complete/", MarkLectureCompleteView.as_view(), name="lecture-complete"),

    # ── Reviews ────────────────────────────────────────────────────
    path("<int:course_id>/reviews/",        CourseReviewListView.as_view(),      name="course-reviews"),
    path("<int:course_id>/reviews/add/",    AddReviewView.as_view(),             name="add-review"),
]

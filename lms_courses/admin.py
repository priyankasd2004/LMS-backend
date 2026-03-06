from django.contrib import admin
from .models import Category, Course, Section, Lecture, Enrollment, LectureProgress, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display  = ("title", "instructor", "category", "level", "status", "price", "is_free", "created_at")
    list_filter   = ("status", "level", "is_free", "category")
    search_fields = ("title", "instructor__username")
    prepopulated_fields = {"slug": ("title",)}
    ordering      = ("-created_at",)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display  = ("title", "course", "order")
    search_fields = ("title", "course__title")
    ordering      = ("course", "order")


@admin.register(Lecture)
class LectureAdmin(admin.ModelAdmin):
    list_display  = ("title", "section", "lecture_type", "duration", "is_preview", "order")
    list_filter   = ("lecture_type", "is_preview")
    search_fields = ("title", "section__title")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display  = ("student", "course", "enrolled_at", "is_active", "completed")
    list_filter   = ("is_active", "completed")
    search_fields = ("student__username", "course__title")


@admin.register(LectureProgress)
class LectureProgressAdmin(admin.ModelAdmin):
    list_display  = ("enrollment", "lecture", "is_completed", "watched_at")
    list_filter   = ("is_completed",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ("student", "course", "rating", "created_at")
    list_filter   = ("rating",)
    search_fields = ("student__username", "course__title")

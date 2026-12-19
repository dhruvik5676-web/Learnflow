
from django.contrib import admin

from .models import Category, Course, Lesson, CourseReview, Tag
from .tagging import tag_course, tag_lesson


admin.site.register(Category)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        # Automatically generate AI tags
        tag_course(form.instance)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        # Automatically generate AI tags
        tag_lesson(form.instance)


@admin.register(CourseReview)
class CourseReviewAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'course',
        'rating',
        'created_at',
    )

    list_filter = (
        'rating',
        'created_at',
    )

    search_fields = (
        'student__username',
        'course__title',
        'review',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):

    list_display = ('name',)
    search_fields = ('name',)

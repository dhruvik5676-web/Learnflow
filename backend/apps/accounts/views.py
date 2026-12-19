
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Enrollment, LessonProgress, UserProfile, Wishlist
from .forms import UserUpdateForm, ProfileUpdateForm

from apps.curriculum.models import Course, Lesson
from apps.assessments.models import QuizAttempt


def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)
        return redirect('dashboard')

    return render(request, 'accounts/register.html')


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


def user_logout(request):

    if request.method == 'POST':
        logout(request)

    return redirect('login')


@login_required
def dashboard(request):

    student = request.user

    enrollments = Enrollment.objects.filter(
        student=student,
        is_active=True
    ).select_related('course')

    total_courses = enrollments.count()

    completed_lessons = LessonProgress.objects.filter(
        student=student,
        is_completed=True
    ).count()

    for enrollment in enrollments:

        total_lessons = enrollment.course.lessons.filter(
            is_published=True
        ).count()

        completed = LessonProgress.objects.filter(
            student=student,
            lesson__course=enrollment.course,
            lesson__is_published=True,
            is_completed=True
        ).count()

        enrollment.progress = (
            round((completed / total_lessons) * 100)
            if total_lessons > 0 else 0
        )

    completed_attempts = QuizAttempt.objects.filter(
        student=student,
        submitted_at__isnull=False
    )

    total_quiz_attempts = completed_attempts.count()

    passed_quizzes = completed_attempts.filter(
        is_passed=True
    ).count()

    failed_quizzes = total_quiz_attempts - passed_quizzes

    valid_attempts = [
        attempt for attempt in completed_attempts
        if attempt.total_questions > 0
    ]

    average_quiz_score = (
        round(
            sum(
                (attempt.score / attempt.total_questions) * 100
                for attempt in valid_attempts
            ) / len(valid_attempts),
            2
        )
        if valid_attempts else 0
    )

    context = {
        'student': student,
        'total_courses': total_courses,
        'completed_lessons': completed_lessons,
        'enrollments': enrollments,
        'total_quiz_attempts': total_quiz_attempts,
        'passed_quizzes': passed_quizzes,
        'failed_quizzes': failed_quizzes,
        'average_quiz_score': average_quiz_score,
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )


@login_required
def enroll_course(request, course_slug):

    if request.method != 'POST':
        return redirect('course_detail', slug=course_slug)

    course = get_object_or_404(
        Course,
        slug=course_slug,
        is_published=True
    )

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course,
        defaults={'is_active': True}
    )

    if created:
        messages.success(
            request,
            'Successfully enrolled in this course!'
        )

    elif not enrollment.is_active:

        enrollment.is_active = True
        enrollment.save(update_fields=['is_active'])

        messages.success(
            request,
            'Your course enrollment has been reactivated!'
        )

    else:
        messages.info(
            request,
            'You are already enrolled in this course.'
        )

    return redirect('course_detail', slug=course.slug)


@login_required
def profile(request):

    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        user_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=user_profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            user_form.save()
            profile_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('profile')

    else:

        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=user_profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'user_profile': user_profile,
    }

    return render(
        request,
        'accounts/profile.html',
        context
    )


@login_required
def my_courses(request):

    enrollments = Enrollment.objects.filter(
        student=request.user,
        is_active=True
    ).select_related('course', 'course__category')

    context = {
        'enrollments': enrollments,
    }

    return render(
        request,
        'accounts/my_courses.html',
        context
    )


@login_required
def course_learning(request, course_slug):

    enrollment = get_object_or_404(
        Enrollment,
        student=request.user,
        course__slug=course_slug,
        is_active=True
    )

    course = enrollment.course

    lessons = course.lessons.filter(
        is_published=True
    ).order_by('order', 'id')

    completed_lesson_ids = LessonProgress.objects.filter(
        student=request.user,
        lesson__course=course,
        is_completed=True
    ).values_list('lesson_id', flat=True)

    total_lessons = lessons.count()
    completed_count = len(completed_lesson_ids)

    progress_percentage = (
        round((completed_count / total_lessons) * 100)
        if total_lessons > 0 else 0
    )

    # Find the last viewed lesson
    last_progress = LessonProgress.objects.filter(
        student=request.user,
        lesson__course=course,
        lesson__is_published=True
    ).select_related(
        'lesson'
    ).order_by('-last_viewed_at').first()

    last_lesson = (
        last_progress.lesson
        if last_progress else lessons.first()
    )

    context = {
        'course': course,
        'lessons': lessons,
        'enrollment': enrollment,
        'completed_lesson_ids': completed_lesson_ids,
        'total_lessons': total_lessons,
        'completed_count': completed_count,
        'progress_percentage': progress_percentage,
        'last_lesson': last_lesson,
    }

    return render(
        request,
        'accounts/course_learning.html',
        context
    )


@login_required
def lesson_detail(request, course_slug, lesson_id):

    enrollment = get_object_or_404(
        Enrollment,
        student=request.user,
        course__slug=course_slug,
        is_active=True
    )

    course = enrollment.course

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
        course=course,
        is_published=True
    )

    lessons = list(
        course.lessons.filter(
            is_published=True
        ).order_by('order', 'id')
    )

    lesson_index = lessons.index(lesson)

    previous_lesson = (
        lessons[lesson_index - 1]
        if lesson_index > 0 else None
    )

    next_lesson = (
        lessons[lesson_index + 1]
        if lesson_index < len(lessons) - 1 else None
    )

    # Create or update last viewed lesson
    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson
    )

    progress.save(
        update_fields=['last_viewed_at']
    )

    context = {
        'course': course,
        'lesson': lesson,
        'lessons': lessons,
        'is_completed': progress.is_completed,
        'previous_lesson': previous_lesson,
        'next_lesson': next_lesson,
    }

    return render(
        request,
        'accounts/lesson_detail.html',
        context
    )


@login_required
def mark_lesson_completed(request, course_slug, lesson_id):

    if request.method != 'POST':
        return redirect(
            'lesson_detail',
            course_slug=course_slug,
            lesson_id=lesson_id
        )

    enrollment = get_object_or_404(
        Enrollment,
        student=request.user,
        course__slug=course_slug,
        is_active=True
    )

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
        course=enrollment.course,
        is_published=True
    )

    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson
    )

    progress.is_completed = True
    progress.completed_at = timezone.now()

    progress.save()

    total_lessons = Lesson.objects.filter(
        course=enrollment.course,
        is_published=True
    ).count()

    completed_lessons = LessonProgress.objects.filter(
        student=request.user,
        lesson__course=enrollment.course,
        lesson__is_published=True,
        is_completed=True
    ).count()

    if total_lessons > 0 and completed_lessons >= total_lessons:

        from apps.certificates.models import Certificate
        import uuid

        certificate, created = Certificate.objects.get_or_create(
            student=request.user,
            course=enrollment.course,
            defaults={
                'certificate_id': f"LF-{uuid.uuid4().hex[:12].upper()}"
            }
        )

        if created:
            messages.success(
                request,
                'Congratulations! Your course completion certificate has been generated!'
            )

    messages.success(
        request,
        'Lesson marked as completed successfully!'
    )

    return redirect(
        'lesson_detail',
        course_slug=course_slug,
        lesson_id=lesson_id
    )


@login_required
def add_to_wishlist(request, course_id):

    if request.method != 'POST':
        return redirect('course_list')

    course = get_object_or_404(
        Course,
        id=course_id,
        is_published=True
    )

    wishlist_item, created = Wishlist.objects.get_or_create(
        student=request.user,
        course=course
    )

    if created:
        messages.success(
            request,
            'Course added to your wishlist!'
        )
    else:
        messages.info(
            request,
            'This course is already in your wishlist.'
        )

    return redirect(
        request.META.get('HTTP_REFERER', 'course_list')
    )


@login_required
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        student=request.user
    ).select_related(
        'course',
        'course__category',
        'course__instructor'
    )

    return render(
        request,
        'accounts/wishlist.html',
        {'wishlist_items': wishlist_items}
    )


@login_required
def remove_from_wishlist(request, course_id):

    if request.method != 'POST':
        return redirect('wishlist')

    wishlist_item = get_object_or_404(
        Wishlist,
        student=request.user,
        course_id=course_id
    )

    wishlist_item.delete()

    messages.success(
        request,
        'Course removed from your wishlist!'
    )

    return redirect('wishlist')

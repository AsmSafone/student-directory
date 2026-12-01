"""Views for the student/course directory.

Each model gets the full CRUD flow:

* list   - GET, renders every record (courses prefetched where needed)
* detail - GET, renders one record or 404s
* create - GET shows a blank form, POST validates and saves
* update - GET shows a bound form, POST validates and saves
* delete - GET shows a confirmation page, POST performs the deletion

Security rules applied throughout:

* GET requests are read-only; every mutation happens on POST.
* CSRF protection stays enabled (csrf_token in every form).
* Every action ends in a named redirect plus a flash message, so
  users always land on a useful page with clear feedback.
"""

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import CourseForm, StudentForm
from .models import Course, Student


# ---------------------------------------------------------------------------
# Students
# ---------------------------------------------------------------------------


def student_list(request):
    students = Student.objects.prefetch_related("courses").order_by("name")
    return render(request, "directory/student_list.html", {"students": students})


def student_detail(request, pk):
    student = get_object_or_404(Student.objects.prefetch_related("courses"), pk=pk)
    return render(request, "directory/student_detail.html", {"student": student})


def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        messages.success(request, f"Student “{student.name}” saved.")
        return redirect("directory:student_detail", pk=student.pk)
    return render(
        request,
        "directory/student_form.html",
        {
            "form": form,
            "verb": "Add",
            "noun": "student",
            "cancel_url": reverse("directory:student_list"),
        },
    )


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        messages.success(request, f"Student “{student.name}” updated.")
        return redirect("directory:student_detail", pk=student.pk)
    return render(
        request,
        "directory/student_form.html",
        {
            "form": form,
            "verb": "Edit",
            "noun": "student",
            "object": student,
            "cancel_url": reverse("directory:student_detail", args=[student.pk]),
        },
    )


def student_delete(request, pk):
    """Confirm (GET) then perform (POST) the deletion.

    The destructive action is POST-only: a GET on this URL only ever
    renders the confirmation page and never touches the database.
    """
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        name = student.name
        student.delete()
        messages.success(request, f"Student “{name}” deleted.")
        return redirect("directory:student_list")
    return render(
        request,
        "directory/student_confirm_delete.html",
        {"student": student},
    )


# ---------------------------------------------------------------------------
# Courses
# ---------------------------------------------------------------------------


def course_list(request):
    courses = Course.objects.annotate(student_count=Count("students")).order_by("title")
    return render(request, "directory/course_list.html", {"courses": courses})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    return render(request, "directory/course_detail.html", {"course": course})


def course_create(request):
    form = CourseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        course = form.save()
        messages.success(request, f"Course “{course.title}” saved.")
        return redirect("directory:course_detail", pk=course.pk)
    return render(
        request,
        "directory/course_form.html",
        {
            "form": form,
            "verb": "Add",
            "noun": "course",
            "cancel_url": reverse("directory:course_list"),
        },
    )


def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == "POST" and form.is_valid():
        course = form.save()
        messages.success(request, f"Course “{course.title}” updated.")
        return redirect("directory:course_detail", pk=course.pk)
    return render(
        request,
        "directory/course_form.html",
        {
            "form": form,
            "verb": "Edit",
            "noun": "course",
            "object": course,
            "cancel_url": reverse("directory:course_detail", args=[course.pk]),
        },
    )


def course_delete(request, pk):
    """Confirm (GET) then perform (POST) the deletion."""
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        title = course.title
        course.delete()
        messages.success(request, f"Course “{title}” deleted.")
        return redirect("directory:course_list")
    return render(
        request,
        "directory/course_confirm_delete.html",
        {"course": course},
    )

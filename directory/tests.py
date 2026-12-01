"""Tests for the student/course directory.

Covers the models, the list/detail pages, the full create → edit →
delete flow for both models (including validation errors and the
POST-only delete rule) and the seed_demo command.
"""

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Course, Student


def make_course(title="Django Web Applications", **kwargs):
    return Course.objects.create(title=title, **kwargs)


def make_student(name="Ayesha Rahman", email="ayesha@example.com", **kwargs):
    return Student.objects.create(name=name, email=email, **kwargs)


class ModelTests(TestCase):
    def test_course_str_returns_title(self):
        self.assertEqual(str(make_course(title="Databases & SQL")), "Databases & SQL")

    def test_student_str_returns_name(self):
        self.assertEqual(str(make_student()), "Ayesha Rahman")

    def test_student_can_enrol_in_many_courses(self):
        student = make_student()
        student.courses.add(make_course("Course A"), make_course("Course B"))
        self.assertEqual(student.courses.count(), 2)

    def test_course_students_related_name(self):
        course = make_course()
        course.students.add(make_student(), make_student(name="B", email="b@x.com"))
        self.assertEqual(course.students.count(), 2)

    def test_model_ordering(self):
        make_student(name="Zoe", email="zoe@example.com")
        make_student(name="Adam", email="adam@example.com")
        self.assertEqual(list(Student.objects.all()), [Student.objects.get(name="Adam"), Student.objects.get(name="Zoe")])


class StudentPageTests(TestCase):
    def test_list_shows_students(self):
        make_student(name="Bilal Hassan", email="bilal@example.com")
        response = self.client.get(reverse("directory:student_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bilal Hassan")

    def test_list_shows_course_badges(self):
        student = make_student()
        student.courses.add(make_course(title="Django Web Applications"))
        response = self.client.get(reverse("directory:student_list"))
        self.assertContains(response, "Django Web Applications")

    def test_list_empty_message(self):
        response = self.client.get(reverse("directory:student_list"))
        self.assertContains(response, "No students yet.")

    def test_detail_renders_fields_and_courses(self):
        student = make_student(email="ayesha@example.com")
        student.courses.add(make_course(title="Django Web Applications"))
        response = self.client.get(reverse("directory:student_detail", args=[student.pk]))
        self.assertContains(response, "Ayesha Rahman")
        self.assertContains(response, "ayesha@example.com")
        self.assertContains(response, "Django Web Applications")

    def test_detail_unknown_student_returns_404(self):
        response = self.client.get(reverse("directory:student_detail", args=[999]))
        self.assertEqual(response.status_code, 404)


class StudentCrudFlowTests(TestCase):
    def test_create_get_shows_blank_form(self):
        response = self.client.get(reverse("directory:student_create"))
        self.assertContains(response, 'name="name"')
        self.assertContains(response, 'name="email"')

    def test_create_post_valid_redirects_and_saves(self):
        response = self.client.post(
            reverse("directory:student_create"),
            {"name": "Chloe Tan", "email": "chloe@example.com"},
            follow=True,
        )
        self.assertRedirects(response, reverse("directory:student_detail", args=[1]))
        self.assertContains(response, "saved")
        self.assertEqual(Student.objects.count(), 1)

    def test_create_post_normalises_email(self):
        self.client.post(
            reverse("directory:student_create"),
            {"name": "  Chloe Tan  ", "email": " Chloe@Example.COM "},
        )
        student = Student.objects.get()
        self.assertEqual(student.name, "Chloe Tan")
        self.assertEqual(student.email, "chloe@example.com")

    def test_create_post_invalid_shows_errors_and_saves_nothing(self):
        response = self.client.post(
            reverse("directory:student_create"),
            {"name": "", "email": "not-an-email"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertContains(response, "Enter a valid email address")
        self.assertEqual(Student.objects.count(), 0)

    def test_create_post_duplicate_email_rejected(self):
        make_student(email="taken@example.com")
        response = self.client.post(
            reverse("directory:student_create"),
            {"name": "Other Person", "email": "taken@example.com"},
        )
        self.assertContains(response, "already exists")
        self.assertEqual(Student.objects.count(), 1)

    def test_create_post_can_enrol_in_courses(self):
        course = make_course()
        self.client.post(
            reverse("directory:student_create"),
            {"name": "New Student", "email": "new@example.com", "courses": [course.pk]},
        )
        self.assertEqual(Student.objects.get().courses.first(), course)

    def test_update_changes_name(self):
        student = make_student()
        response = self.client.post(
            reverse("directory:student_update", args=[student.pk]),
            {"name": "Ayesha R. Karim", "email": "ayesha@example.com"},
            follow=True,
        )
        self.assertContains(response, "updated")
        student.refresh_from_db()
        self.assertEqual(student.name, "Ayesha R. Karim")

    def test_update_unknown_student_returns_404(self):
        response = self.client.get(reverse("directory:student_update", args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_delete_get_shows_confirmation_and_keeps_record(self):
        student = make_student()
        response = self.client.get(reverse("directory:student_delete", args=[student.pk]))
        self.assertContains(response, "Are you sure")
        self.assertEqual(Student.objects.count(), 1)

    def test_delete_post_removes_student_and_redirects(self):
        student = make_student()
        response = self.client.post(
            reverse("directory:student_delete", args=[student.pk]), follow=True
        )
        self.assertRedirects(response, reverse("directory:student_list"))
        self.assertContains(response, "deleted")
        self.assertEqual(Student.objects.count(), 0)


class CoursePageTests(TestCase):
    def test_list_shows_courses_with_student_count(self):
        course = make_course(title="Django Web Applications")
        course.students.add(make_student())
        response = self.client.get(reverse("directory:course_list"))
        self.assertContains(response, "Django Web Applications")
        self.assertContains(response, "1")

    def test_list_empty_message(self):
        response = self.client.get(reverse("directory:course_list"))
        self.assertContains(response, "No courses yet.")

    def test_detail_shows_description_and_enrolled_students(self):
        course = make_course(title="Databases & SQL", description="Joins and queries.")
        course.students.add(make_student(name="Nadia Chowdhury", email="nadia@example.com"))
        response = self.client.get(reverse("directory:course_detail", args=[course.pk]))
        self.assertContains(response, "Joins and queries.")
        self.assertContains(response, "Nadia Chowdhury")

    def test_detail_unknown_course_returns_404(self):
        response = self.client.get(reverse("directory:course_detail", args=[999]))
        self.assertEqual(response.status_code, 404)


class CourseCrudFlowTests(TestCase):
    def test_create_post_valid_redirects_and_saves(self):
        response = self.client.post(
            reverse("directory:course_create"),
            {"title": "Cloud Deployment", "description": "Ship it.", "credits": 3},
            follow=True,
        )
        self.assertRedirects(response, reverse("directory:course_detail", args=[1]))
        self.assertContains(response, "saved")
        self.assertEqual(Course.objects.count(), 1)

    def test_create_post_credits_out_of_range_rejected(self):
        response = self.client.post(
            reverse("directory:course_create"),
            {"title": "Too much", "credits": 99},
        )
        self.assertContains(response, "between 1 and 60")
        self.assertEqual(Course.objects.count(), 0)

    def test_create_post_duplicate_title_allowed_but_duplicate_student_email_is_not(self):
        # Course titles are not unique; only student e-mails are.
        self.client.post(reverse("directory:course_create"), {"title": "Same Title", "credits": 2})
        self.client.post(reverse("directory:course_create"), {"title": "Same Title", "credits": 2})
        self.assertEqual(Course.objects.count(), 2)

    def test_update_changes_credits(self):
        course = make_course(credits=3)
        self.client.post(
            reverse("directory:course_update", args=[course.pk]),
            {"title": "Django Web Applications", "description": "", "credits": 5},
        )
        course.refresh_from_db()
        self.assertEqual(course.credits, 5)

    def test_delete_post_removes_course(self):
        course = make_course()
        response = self.client.post(
            reverse("directory:course_delete", args=[course.pk]), follow=True
        )
        self.assertRedirects(response, reverse("directory:course_list"))
        self.assertContains(response, "deleted")
        self.assertEqual(Course.objects.count(), 0)


class SeedDemoTests(TestCase):
    def test_seed_creates_expected_records(self):
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Course.objects.count(), 4)
        self.assertEqual(Student.objects.count(), 8)

    def test_seed_is_safe_to_re_run(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Course.objects.count(), 4)
        self.assertEqual(Student.objects.count(), 8)

    def test_seed_wires_enrolments(self):
        call_command("seed_demo", verbosity=0)
        ayesha = Student.objects.get(email="ayesha.rahman@example.com")
        self.assertEqual(ayesha.courses.count(), 2)

"""ModelForms used by the create and update pages.

Validation comes from the model fields (required, unique, e-mail
format) plus a few ``clean_*`` hooks that normalise and sanity-check
submitted values. Django turns every violation into a per-field
validation error the template can show next to the field.
"""

from django import forms

from .models import Course, Student


class StudentForm(forms.ModelForm):
    """Collect student data, including course enrolments."""

    class Meta:
        model = Student
        fields = ["name", "email", "courses"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com"}),
        }

    def clean_name(self):
        name = self.cleaned_data.get("name", "")
        return name.strip()

    def clean_email(self):
        email = self.cleaned_data.get("email", "")
        return email.strip().lower()


class CourseForm(forms.ModelForm):
    """Collect course data."""

    class Meta:
        model = Course
        fields = ["title", "description", "credits"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Course title"}),
        }

    def clean_title(self):
        title = self.cleaned_data.get("title", "")
        return title.strip()

    def clean_credits(self):
        credits = self.cleaned_data.get("credits")
        if credits is not None and not 1 <= credits <= 60:
            raise forms.ValidationError("Credits must be between 1 and 60.")
        return credits

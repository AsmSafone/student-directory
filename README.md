# Student Directory

A small Django application built for **Full Stack Development Week 5.1
(Python Backend Foundations & Django)**. It manages students and the
courses they enrol in, and demonstrates the full request → MVT →
response lifecycle: models, migrations, ORM queries, validated CRUD
forms, flash messages and the Django admin.

## Features

- Student and course list + detail pages
- Validated create/update forms (`ModelForm` + `clean_*` validators)
- POST-only deletions behind an explicit confirmation page
- Success/error flash messages with named redirects
- Many-to-many enrolment (students ↔ courses)
- Django admin for staff-facing management
- CSRF protection and template escaping (Django defaults, kept enabled)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo       # optional: 4 courses + 8 demo students
python manage.py createsuperuser # optional: staff account for /admin/
python manage.py runserver
```

Open <http://127.0.0.1:8000/> — the admin lives at <http://127.0.0.1:8000/admin/>.

## Tests

```bash
python manage.py test
```

## Route map

| Route | Page | Methods |
| --- | --- | --- |
| `/` | Student list | GET |
| `/students/new/` | Create student | GET / POST |
| `/students/<id>/` | Student detail | GET |
| `/students/<id>/edit/` | Update student | GET / POST |
| `/students/<id>/delete/` | Delete student (confirmation) | GET confirm, POST deletes |
| `/courses/` | Course list | GET |
| `/courses/new/` | Create course | GET / POST |
| `/courses/<id>/` | Course detail | GET |
| `/courses/<id>/edit/` | Update course | GET / POST |
| `/courses/<id>/delete/` | Delete course (confirmation) | GET confirm, POST deletes |
| `/admin/` | Django admin | staff only |

## Project structure

```
config/      project configuration (settings.py, root urls.py)
directory/   the application
  models.py    Student & Course models (many-to-many enrolment)
  forms.py     StudentForm & CourseForm with validation
  views.py     list / detail / create / update / delete views
  urls.py      named routes (app_name = "directory")
  templates/   directory/*.html
  static/      directory/styles.css
  management/commands/seed_demo.py
```

# Employee Management System (EMS)

A Django-based Employee Management System for managing employee records, departments, attendance, leave requests, HR dashboard information, monthly reports, and Excel exports.

> **Project status:** Portfolio / learning project. Review and test the application before using it in production.

## Features

- Employee CRUD: create, view, update, and delete employee records.
- Department management.
- JWT authentication with Django REST Framework Simple JWT.
- Group-based access control using Django Groups: `Admin`, `HR`, and `Employee`.
- Attendance records with check-in, check-out, working hours, status, and remarks.
- Attendance check-in/check-out API actions.
- Leave application, approval, and rejection workflows.
- HR/Admin monthly attendance calendar with employee filtering.
- Dashboard with employee statistics, department chart, attendance trend, and pending leave requests.
- Monthly attendance and leave report APIs.
- Excel exports for attendance and leave reports using `openpyxl`.

## Technology stack

- Python 3.14 (the development environment used for this project)
- Django 6.1.4
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite for local development
- Bootstrap 5
- Chart.js
- openpyxl
- Postman for API testing

## Project structure

```text
employee_management/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── employees/
│   ├── migrations/
│   ├── templates/
│   │   └── employees/
│   │       ├── base.html
│   │       ├── dashboard.html
│   │       └── attendance_calendar.html
│   ├── models.py
│   ├── admin.py
│   ├── forms.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── views.py
│   ├── attendance_calendar.py
│   ├── report_views.py
│   ├── report_urls.py
│   ├── api_urls.py
│   └── urls.py
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

The exact files may differ if your local project has changed.

## Prerequisites

- Python version compatible with the Django version in `requirements.txt`.
- Git.
- A GitHub account.
- VS Code or another Python editor.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/employee-management-system.git
cd employee-management-system
```

Replace `YOUR-USERNAME` and use the repository URL provided by GitHub.

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure local settings

For local development, configure `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` in `config/settings.py`.

Never commit real secrets, passwords, API tokens, or your `.env` file. For deployment, load secrets from environment variables and set `DEBUG=False`.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create an administrator

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open:

- Dashboard: http://127.0.0.1:8000/
- Django Admin: http://127.0.0.1:8000/admin/

## Initial role setup

In Django Admin, create Groups named exactly:

- `Admin`
- `HR`
- `Employee`

Assign users to the appropriate groups. For employee self-service features, create a `UserProfile` and link the user to the corresponding `Employee` record. A superuser has administrative access.

The permission implementation described in this project checks Django Group membership. Do not assume that setting only `UserProfile.role` grants permissions unless the permission code explicitly checks that field.

## JWT authentication

Obtain a token:

**POST** `/api/token/`

```json
{
  "username": "your_username",
  "password": "your_password"
}
```

Use the returned access token on protected endpoints:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Refresh a token:

**POST** `/api/token/refresh/`

```json
{
  "refresh": "YOUR_REFRESH_TOKEN"
}
```

## Main API endpoints

| Purpose | Method | Endpoint |
|---|---|---|
| Obtain JWT | POST | `/api/token/` |
| Refresh JWT | POST | `/api/token/refresh/` |
| Employees | GET/POST | `/api/employees/` |
| Employee detail/update/delete | GET/PUT/PATCH/DELETE | `/api/employees/{id}/` |
| Departments | GET/POST | `/api/departments/` |
| Attendance list | GET | `/api/attendance/` |
| Attendance check-in | POST | `/api/attendance/check-in/` |
| Attendance check-out | POST | `/api/attendance/check-out/` |
| Leave requests | GET/POST | `/api/leaves/` |
| Approve leave | POST | `/api/leaves/{id}/approve/` |
| Reject leave | POST | `/api/leaves/{id}/reject/` |
| Attendance report | GET | `/api/reports/attendance/?month=12&year=2026` |
| Leave report | GET | `/api/reports/leaves/?month=12&year=2026` |
| Attendance Excel | GET | `/api/reports/attendance/export/?month=12&year=2026` |
| Leave Excel | GET | `/api/reports/leaves/export/?month=12&year=2026` |

Use an Admin/HR token for leave approval/rejection and HR reports. Approval and rejection actions require **POST**, not GET.

## Attendance calendar

Sign in with an Admin/HR account and open:

```text
http://127.0.0.1:8000/attendance-calendar/
```

Optional filters:

```text
?month=12&year=2026
?month=12&year=2026&employee_id=EMP001
```

The calendar displays attendance records stored in the database. A date without a record is not automatically considered absent.

## Testing

```bash
python manage.py check
python manage.py test
```

Use Postman to test protected API endpoints with a JWT access token.

## Database

The current development configuration uses SQLite. The `db.sqlite3` file is excluded from Git; each developer should create their local database by running migrations. Do not commit real employee or personal data.

## Production security checklist

Before public deployment:

- Set `DEBUG=False`.
- Load a strong `SECRET_KEY` from environment variables.
- Configure `ALLOWED_HOSTS`.
- Use HTTPS and secure cookie settings.
- Review authentication, authorization, and object-level permissions.
- Add automated tests for employee, attendance, and leave workflows.
- Use a production database and configure backups.
- Configure static and media file hosting.
- Do not expose employee salary, contact, or personal information unnecessarily.
- Review and update dependencies regularly.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Commit with a clear message.
5. Open a pull request.

## License

No license has been selected. Without a license file, reuse permissions are not explicitly granted. Add a `LICENSE` file if you want to publish the project under a particular open-source license.

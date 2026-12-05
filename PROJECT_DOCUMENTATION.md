# Employee Management System — Project Documentation

## 1. Overview

The Employee Management System (EMS) is a Django application that combines server-rendered pages with REST API endpoints for common employee and HR workflows.

## 2. Objectives

- Maintain employee and department records.
- Authenticate API users using JWT.
- Restrict access using role/group-based permissions.
- Record attendance check-in and check-out information.
- Submit and review leave requests.
- Display HR summaries and charts.
- Generate monthly attendance and leave reports and Excel files.

## 3. Functional modules

### Employee management

Employee records include employee ID, name, email, phone, department, designation, joining date, salary, status, and timestamps. The web interface supports listing, creating, viewing, updating, and deleting employees.

### Department management

Departments organize employees and are available through the Django Admin and REST API.

### User profiles and access groups

A user profile links a Django user to an employee record. The described permission implementation uses Django Groups named `Admin`, `HR`, and `Employee`, as well as superuser status.

Create those Groups in Django Admin, assign users to them, and link employee accounts to their Employee records through UserProfile. Keep the profile role and Group membership consistent if both are used.

### JWT authentication

Simple JWT endpoints:

- `POST /api/token/`
- `POST /api/token/refresh/`
- `POST /api/token/verify/`

Protected requests use `Authorization: Bearer <access-token>`.

### Attendance

Attendance records are associated with an employee and date and include check-in, check-out, working hours, status, and remarks. The API includes list and check-in/check-out actions. HR/Admin users can view the attendance calendar for all employees.

### Leave management

Employees submit leave requests with leave type, date range, and reason. Requests have Pending, Approved, or Rejected status. HR/Admin users can approve or reject pending requests and record review information.

### Dashboard

The dashboard displays employee totals by status, department distribution, attendance percentage, recent attendance trend counts, pending leave requests, and recent employees.

The attendance percentage is based on attendance entries recorded in the database. It is a simplified metric, not necessarily a workforce-wide scheduled-day attendance rate.

### Reports and Excel exports

Monthly report endpoints accept `month` and `year` query parameters. Excel exports are generated with `openpyxl`.

## 4. Data model summary

| Model | Purpose |
|---|---|
| Department | Department name, description, creation timestamp |
| Employee | Employee identity, contact, job, salary, status, department |
| UserProfile | Connects a Django user with a role and optional employee |
| Attendance | Employee attendance date, times, hours, status |
| LeaveRequest | Leave dates, type, reason, status, and review details |

See `employees/models.py` for the authoritative field definitions and constraints.

## 5. Local setup

1. Create and activate a virtual environment.
2. Install packages from `requirements.txt`.
3. Configure local settings and secrets.
4. Run `python manage.py migrate`.
5. Run `python manage.py createsuperuser`.
6. Create Django Groups `Admin`, `HR`, and `Employee`.
7. Assign users to the correct groups.
8. Link employee users to Employee records through UserProfile.
9. Run `python manage.py runserver`.

## 6. API examples

### Apply for leave

`POST /api/leaves/`

```json
{
  "leave_type": "CASUAL",
  "start_date": "2026-12-10",
  "end_date": "2026-12-12",
  "reason": "Personal work"
}
```

### Approve leave

`POST /api/leaves/1/approve/`

```json
{
  "comment": "Approved by HR"
}
```

### Reject leave

`POST /api/leaves/1/reject/`

```json
{
  "comment": "Leave request rejected by HR"
}
```

Use an Admin/HR access token and replace `1` with the actual leave request ID.

### Attendance

- `POST /api/attendance/check-in/`
- `POST /api/attendance/check-out/`

Depending on the viewset implementation, Admin/HR requests may need an `employee_id` in the request body. Employee users must be linked to their own employee record.

## 7. Implementation considerations

- The current development database is SQLite.
- Permissions use Django Groups; the profile role field alone should not be assumed to grant API access.
- Employee accounts need a linked UserProfile and Employee record for self-service workflows.
- The calendar displays stored attendance records; it does not automatically create absent records.
- The dashboard attendance percentage is calculated from recorded entries.
- Confirm endpoint names and model choice values against the current source if the project has changed.

## 8. Production readiness checklist

- [ ] Load secrets from environment variables.
- [ ] Set `DEBUG=False` and configure `ALLOWED_HOSTS`.
- [ ] Use HTTPS and secure cookie settings.
- [ ] Review role and object-level permissions.
- [ ] Add automated tests for employee, attendance, and leave workflows.
- [ ] Configure a production database and backups.
- [ ] Configure static and media file storage.
- [ ] Do not commit real employee data or database files.
- [ ] Review and pin dependency versions.
- [ ] Add a license if the repository is intended for reuse.


import calendar
from collections import defaultdict
from datetime import date

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.utils import timezone

from .models import Attendance, Employee


@login_required
def attendance_calendar(request):
    # Only Admin and HR can view all employees' attendance
    user = request.user

    if not (
        user.is_superuser
        or user.groups.filter(name__in=['Admin', 'HR']).exists()
    ):
        return HttpResponseForbidden(
            "You do not have permission to view this calendar."
        )

    today = timezone.localdate()

    # Get month and year from URL query parameters
    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))
    except (TypeError, ValueError):
        month, year = today.month, today.year

    if not 1 <= month <= 12 or not 2000 <= year <= 2100:
        month, year = today.month, today.year

    # Optional employee filter
    selected_employee = request.GET.get('employee_id', '').strip()

    employees = Employee.objects.all().order_by('first_name', 'last_name')

    attendance_records = Attendance.objects.filter(
        date__year=year,
        date__month=month
    ).select_related('employee').order_by(
        'date', 'employee__first_name'
    )

    if selected_employee:
        attendance_records = attendance_records.filter(
            employee__employee_id=selected_employee
        )

    # Group attendance records by date
    attendance_by_date = defaultdict(list)

    for record in attendance_records:
        attendance_by_date[record.date].append(record)

    # Build calendar weeks with attendance records
    calendar_obj = calendar.Calendar(firstweekday=0)  # Monday first
    weeks = []

    for week in calendar_obj.monthdatescalendar(year, month):
        week_data = []

        for current_date in week:
            day_data = {
                'date': current_date,
                'day': current_date.day,
                'in_month': current_date.month == month,
                'is_today': current_date == today,
                'records': attendance_by_date.get(current_date, []),
            }

            week_data.append(day_data)

        weeks.append(week_data)

    # Previous and next month navigation
    if month == 1:
        previous_month = 12
        previous_year = year - 1
    else:
        previous_month = month - 1
        previous_year = year

    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    context = {
        'weeks': weeks,
        'month': month,
        'year': year,
        'month_name': calendar.month_name[month],
        'employees': employees,
        'selected_employee': selected_employee,
        'previous_month': previous_month,
        'previous_year': previous_year,
        'next_month': next_month,
        'next_year': next_year,
    }

    return render(
        request,
        'employees/attendance_calendar.html',
        context
    )

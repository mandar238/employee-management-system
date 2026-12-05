
from django.contrib import admin
from .models import Employee, Department, UserProfile, Attendance, LeaveRequest


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'employee_id',
        'first_name',
        'last_name',
        'email',
        'department',
        'designation',
        'status',
    )

    list_filter = ('department', 'status')
    search_fields = (
        'employee_id',
        'first_name',
        'last_name',
        'email',
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'employee', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = (
        'employee',
        'date',
        'check_in',
        'check_out',
        'working_hours',
        'status',
    )

    list_filter = ('date', 'status')
    search_fields = (
        'employee__first_name',
        'employee__last_name',
        'employee__employee_id',
    )

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):

    list_display = (
        'employee',
        'leave_type',
        'start_date',
        'end_date',
        'status',
        'reviewed_by',
    )

    list_filter = ('leave_type', 'status', 'start_date')

    search_fields = (
        'employee__first_name',
        'employee__last_name',
        'employee__employee_id',
    )
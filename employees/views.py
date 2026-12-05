from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Employee, Department
from .forms import EmployeeForm
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import viewsets

from rest_framework.permissions import IsAuthenticated
from .serializers import EmployeeSerializer, DepartmentSerializer

from .permissions import IsAdminOrHR, IsEmployeeOrHR
from rest_framework.permissions import IsAuthenticated

from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from .models import Attendance
from .attendance_serializers import AttendanceSerializer
from calendar import month_name

from .models import LeaveRequest
from .leave_serializers import LeaveRequestSerializer

def employee_list(request):
    employees = Employee.objects.select_related('department').all()

    search = request.GET.get('search', '')
    if search:
        employees = employees.filter(
            first_name__icontains=search
        ) | employees.filter(
            last_name__icontains=search
        ) | employees.filter(
            employee_id__icontains=search
        )

    return render(request, 'employees/employee_list.html', {
        'employees': employees,
        'search': search,
    })


def employee_create(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Employee added successfully!')
            return redirect('employee_list')
    else:
        form = EmployeeForm()

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Add Employee',
    })


def employee_detail(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    return render(request, 'employees/employee_detail.html', {
        'employee': employee,
    })


def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)

        if form.is_valid():
            form.save()
            messages.success(request, 'Employee updated successfully!')
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Edit Employee',
    })


def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        employee.delete()
        messages.success(request, 'Employee deleted successfully!')
        return redirect('employee_list')

    return render(request, 'employees/employee_confirm_delete.html', {
        'employee': employee,
    })


def dashboard(request):
    today = timezone.localdate()

    # Employee statistics
    total_employees = Employee.objects.count()

    active_employees = Employee.objects.filter(
        status='Active'
    ).count()

    inactive_employees = Employee.objects.filter(
        status='Inactive'
    ).count()

    employees_on_leave = Employee.objects.filter(
        status='On Leave'
    ).count()

    # Department-wise employee statistics
    department_data = (
        Employee.objects
        .values('department__name')
        .annotate(total=Count('id'))
        .order_by('department__name')
    )

    department_labels = [
        item['department__name'] or 'Unassigned'
        for item in department_data
    ]

    department_counts = [
        item['total']
        for item in department_data
    ]

    # Current month attendance
    monthly_attendance = Attendance.objects.filter(
        date__year=today.year,
        date__month=today.month
    )

    attendance_stats = monthly_attendance.aggregate(
        total=Count('id'),
        present=Count('id', filter=Q(status='PRESENT')),
        half_day=Count('id', filter=Q(status='HALF_DAY')),
    )

    total_attendance = attendance_stats['total']

    attendance_percentage = 0

    if total_attendance:
        attendance_percentage = round(
            (
                attendance_stats['present']
                + attendance_stats['half_day'] * 0.5
            ) / total_attendance * 100,
            1
        )

    # Pending leave requests
    pending_leaves = LeaveRequest.objects.filter(
        status='PENDING'
    ).count()

    recent_leave_requests = (
        LeaveRequest.objects
        .select_related('employee')
        .filter(status='PENDING')
        .order_by('-applied_at')[:5]
    )

    # Last 6 months attendance trend
    attendance_trend_labels = []
    attendance_trend_counts = []

    for offset in reversed(range(6)):
        month = today.month - offset
        year = today.year

        while month <= 0:
            month += 12
            year -= 1

        monthly_present = Attendance.objects.filter(
            date__year=year,
            date__month=month,
            status='PRESENT'
        ).count()

        attendance_trend_labels.append(month_name[month])
        attendance_trend_counts.append(monthly_present)

    # Recent employees
    recent_employees = (
        Employee.objects
        .select_related('department')
        .order_by('-created_at')[:5]
    )

    context = {
        'total_employees': total_employees,
        'active_employees': active_employees,
        'inactive_employees': inactive_employees,
        'employees_on_leave': employees_on_leave,

        'department_labels': department_labels,
        'department_counts': department_counts,

        'attendance_percentage': attendance_percentage,
        'total_attendance': total_attendance,

        'pending_leaves': pending_leaves,
        'recent_leave_requests': recent_leave_requests,

        'attendance_trend_labels': attendance_trend_labels,
        'attendance_trend_counts': attendance_trend_counts,

        'recent_employees': recent_employees,
    }

    return render(request, 'employees/dashboard.html', context)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related('department').all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAuthenticated]


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrHR]



class EmployeeViewSet(viewsets.ModelViewSet):

    serializer_class = EmployeeSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser or user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            return Employee.objects.select_related(
                'department'
            ).all()

        if user.groups.filter(name='Employee').exists():
            return Employee.objects.filter(
                user_profile__user=user
            ).select_related('department')

        return Employee.objects.none()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsEmployeeOrHR()]

        return [IsAdminOrHR()]


class AttendanceViewSet(viewsets.ModelViewSet):

    serializer_class = AttendanceSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser or user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            return Attendance.objects.select_related(
                'employee'
            ).all()

        return Attendance.objects.filter(
            employee__user_profile__user=user
        ).select_related('employee')

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'check_in', 'check_out']:
            return [IsEmployeeOrHR()]

        return [IsAdminOrHR()]

    def get_employee(self):
        user = self.request.user

        if user.is_superuser or user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            employee_id = self.request.data.get('employee_id')

            if not employee_id:
                return None

            return Employee.objects.filter(
                pk=employee_id
            ).first()

        return Employee.objects.filter(
            user_profile__user=user
        ).first()

    @action(detail=False, methods=['post'], url_path='check-in')
    def check_in(self, request):

        employee = self.get_employee()

        if not employee:
            return Response(
                {'error': 'Employee not found or not linked to this user.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        today = timezone.localdate()

        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today
        )

        if attendance.check_in:
            return Response(
                {'error': 'Already checked in today.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        attendance.check_in = timezone.localtime().time()
        attendance.status = 'PRESENT'
        attendance.save()

        return Response(
            AttendanceSerializer(attendance).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'], url_path='check-out')
    def check_out(self, request):

        employee = self.get_employee()

        if not employee:
            return Response(
                {'error': 'Employee not found or not linked to this user.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        today = timezone.localdate()

        attendance = Attendance.objects.filter(
            employee=employee,
            date=today
        ).first()

        if not attendance or not attendance.check_in:
            return Response(
                {'error': 'Please check in before checking out.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if attendance.check_out:
            return Response(
                {'error': 'Already checked out today.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        now = timezone.localtime()
        attendance.check_out = now.time()

        start = datetime.combine(today, attendance.check_in)
        end = datetime.combine(today, attendance.check_out)

        if end < start:
            end += timedelta(days=1)

        hours = Decimal(str((end - start).total_seconds() / 3600))

        attendance.working_hours = hours.quantize(
            Decimal('0.01')
        )

        attendance.save()

        return Response(AttendanceSerializer(attendance).data)


class LeaveRequestViewSet(viewsets.ModelViewSet):

    serializer_class = LeaveRequestSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser or user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            return LeaveRequest.objects.select_related(
                'employee', 'reviewed_by'
            ).all()

        return LeaveRequest.objects.filter(
            employee__user_profile__user=user
        ).select_related('employee', 'reviewed_by')

    def get_permissions(self):
        if self.action in ['approve', 'reject', 'destroy']:
            return [IsAdminOrHR()]

        return [IsEmployeeOrHR()]

    def perform_create(self, serializer):
        employee = Employee.objects.filter(
            user_profile__user=self.request.user
        ).first()

        if not employee:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                'Your user account is not linked to an employee record.'
            )

        serializer.save(employee=employee)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):

        leave = self.get_object()

        if leave.status != 'PENDING':
            return Response(
                {'error': 'Only pending requests can be approved.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        leave.status = 'APPROVED'
        leave.reviewed_by = request.user
        leave.review_comment = request.data.get('comment', '')
        leave.reviewed_at = timezone.now()
        leave.save()

        return Response({
            'message': 'Leave approved successfully.',
            'status': leave.status,
        })

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):

        leave = self.get_object()

        if leave.status != 'PENDING':
            return Response(
                {'error': 'Only pending requests can be rejected.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        leave.status = 'REJECTED'
        leave.reviewed_by = request.user
        leave.review_comment = request.data.get('comment', '')
        leave.reviewed_at = timezone.now()
        leave.save()

        return Response({
            'message': 'Leave rejected successfully.',
            'status': leave.status,
        })

    def perform_create(self, serializer):
        user = self.request.user
        profile = getattr(user, 'profile', None)
        employee = getattr(profile, 'employee', None) if profile else None

        if not employee:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                'Your account is not linked to an employee record.'
            )

        serializer.save(employee=employee)

from datetime import date
from io import BytesIO

from django.http import HttpResponse
from django.db.models import Count
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from .models import Employee, Attendance, LeaveRequest
from .permissions import IsAdminOrHR


class AttendanceReportView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        month = int(request.query_params.get('month', date.today().month))
        year = int(request.query_params.get('year', date.today().year))

        if not 1 <= month <= 12 or year < 2000:
            return Response(
                {'error': 'Invalid month or year.'},
                status=400
            )

        employees = Employee.objects.all()
        report = []

        for employee in employees:
            records = Attendance.objects.filter(
                employee=employee,
                date__month=month,
                date__year=year
            )

            report.append({
                'employee_id': employee.employee_id,
                'employee_name': f'{employee.first_name} {employee.last_name}',
                'present_days': records.filter(status='PRESENT').count(),
                'absent_days': records.filter(status='ABSENT').count(),
                'half_days': records.filter(status='HALF_DAY').count(),
                'total_records': records.count(),
            })

        return Response({
            'month': month,
            'year': year,
            'report': report
        })


class LeaveReportView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        month = int(request.query_params.get('month', date.today().month))
        year = int(request.query_params.get('year', date.today().year))

        if not 1 <= month <= 12 or year < 2000:
            return Response(
                {'error': 'Invalid month or year.'},
                status=400
            )

        leaves = LeaveRequest.objects.filter(
            start_date__month=month,
            start_date__year=year
        ).select_related('employee')

        report = []

        for leave in leaves:
            report.append({
                'employee': leave.employee.employee_id,
                'employee_name': leave.employee.first_name,
                'leave_type': leave.leave_type,
                'start_date': leave.start_date,
                'end_date': leave.end_date,
                'total_days': leave.total_days,
                'status': leave.status,
            })

        return Response({
            'month': month,
            'year': year,
            'report': report
        })


def create_excel_response(title, headers, rows, filename):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title

    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(
            start_color='1F4E78',
            end_color='1F4E78',
            fill_type='solid'
        )
        cell.alignment = Alignment(horizontal='center')

    for row in rows:
        sheet.append(row)

    sheet.freeze_panes = 'A2'
    sheet.auto_filter.ref = sheet.dimensions

    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or '')) for cell in column
        )
        sheet.column_dimensions[column[0].column_letter].width = max_length + 3

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response


class AttendanceExcelExportView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        month = int(request.query_params.get('month', date.today().month))
        year = int(request.query_params.get('year', date.today().year))

        records = Attendance.objects.filter(
            date__month=month,
            date__year=year
        ).select_related('employee')

        rows = [
            [
                record.employee.employee_id,
                record.employee.first_name,
                record.date,
                record.check_in,
                record.check_out,
                record.working_hours,
                record.status,
            ]
            for record in records
        ]

        return create_excel_response(
            'Attendance',
            ['Employee ID', 'Employee Name', 'Date', 'Check In',
             'Check Out', 'Working Hours', 'Status'],
            rows,
            'attendance_report.xlsx'
        )


class LeaveExcelExportView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        month = int(request.query_params.get('month', date.today().month))
        year = int(request.query_params.get('year', date.today().year))

        records = LeaveRequest.objects.filter(
            start_date__month=month,
            start_date__year=year
        ).select_related('employee')

        rows = [
            [
                record.employee.employee_id,
                record.employee.first_name,
                record.leave_type,
                record.start_date,
                record.end_date,
                record.total_days,
                record.status,
            ]
            for record in records
        ]

        return create_excel_response(
            'Leave Report',
            ['Employee ID', 'Employee Name', 'Leave Type',
             'Start Date', 'End Date', 'Total Days', 'Status'],
            rows,
            'leave_report.xlsx'
        )

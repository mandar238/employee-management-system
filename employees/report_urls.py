from django.urls import path
from .report_views import (
    AttendanceReportView,
    LeaveReportView,
    AttendanceExcelExportView,
    LeaveExcelExportView,
)

urlpatterns = [
    path('attendance/', AttendanceReportView.as_view(), name='attendance-report'),
    path('leaves/', LeaveReportView.as_view(), name='leave-report'),
    path('attendance/export/', AttendanceExcelExportView.as_view(), name='attendance-export'),
    path('leaves/export/', LeaveExcelExportView.as_view(), name='leave-export'),
]
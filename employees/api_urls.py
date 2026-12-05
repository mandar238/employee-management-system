from rest_framework.routers import DefaultRouter

from .views import (
    EmployeeViewSet,
    DepartmentViewSet,
    AttendanceViewSet,
    LeaveRequestViewSet,
)

router = DefaultRouter()

router.register('employees', EmployeeViewSet, basename='employee-api')
router.register('departments', DepartmentViewSet, basename='department-api')
router.register('attendance', AttendanceViewSet, basename='attendance-api')
router.register('leaves', LeaveRequestViewSet, basename='leave-api')

urlpatterns = router.urls

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrHR(BasePermission):

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.groups.filter(name='Admin').exists():
            return True

        return request.user.groups.filter(name='HR').exists()


class IsEmployeeOrHR(BasePermission):

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            return True

        return request.user.groups.filter(
            name='Employee'
        ).exists()

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True

        if request.user.groups.filter(
            name__in=['Admin', 'HR']
        ).exists():
            return True

        if request.user.groups.filter(name='Employee').exists():
            try:
                return obj.user_profile.user_id == request.user.id
            except AttributeError:
                return False

        return False

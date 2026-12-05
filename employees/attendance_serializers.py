
from rest_framework import serializers
from .models import Attendance


class AttendanceSerializer(serializers.ModelSerializer):

    employee_name = serializers.CharField(
        source='employee.first_name',
        read_only=True
    )

    employee_id = serializers.CharField(
        source='employee.employee_id',
        read_only=True
    )

    class Meta:
        model = Attendance
        fields = '__all__'
        read_only_fields = [
            'working_hours',
            'created_at',
        ]

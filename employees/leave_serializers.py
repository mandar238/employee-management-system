
from rest_framework import serializers
from .models import LeaveRequest


class LeaveRequestSerializer(serializers.ModelSerializer):

    employee_name = serializers.CharField(
        source='employee.first_name',
        read_only=True
    )

    total_days = serializers.IntegerField(read_only=True)

    class Meta:
        model = LeaveRequest
        fields = '__all__'

        read_only_fields = [
            'employee',
            'status',
            'reviewed_by',
            'reviewed_at',
            'review_comment',
            'applied_at',
        ]

    
def validate(self, data):
    start_date = data.get(
        'start_date',
        getattr(self.instance, 'start_date', None)
    )

    end_date = data.get(
        'end_date',
        getattr(self.instance, 'end_date', None)
    )

    if start_date and end_date and end_date < start_date:
        raise serializers.ValidationError(
            'End date cannot be earlier than start date.'
        )

    if start_date and end_date:
        request = self.context.get('request')
        user = request.user if request else None

        profile = getattr(user, 'profile', None) if user else None
        employee = getattr(profile, 'employee', None) if profile else None

        if not employee and not self.instance:
            raise serializers.ValidationError(
                'Your user account is not linked to an employee profile. '
                'Please contact HR.'
            )

        if employee:
            overlapping = LeaveRequest.objects.filter(
                employee=employee,
                start_date__lte=end_date,
                end_date__gte=start_date,
                status__in=['PENDING', 'APPROVED']
            )

            if self.instance:
                overlapping = overlapping.exclude(
                    pk=self.instance.pk
                )

            if overlapping.exists():
                raise serializers.ValidationError(
                    'You already have a pending or approved leave '
                    'request for these dates.'
                )

    return data

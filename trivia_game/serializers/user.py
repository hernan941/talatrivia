from rest_framework import serializers
from ..models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta: #type: ignore
        model = User
        fields = ['id', 'username', 'email', 'password', 'is_staff']
        extra_kwargs = {'password': {'write_only': True}}


    def validate_is_staff(self, value: bool) -> bool:
        if 'is_staff' in self.initial_data and not self.context['request'].user.is_superuser:
            raise serializers.ValidationError(
                "Solo los superadministradores pueden modificar permisos de staff."
            )
        return value
    
    def create(self, validated_data):
        return User.objects.create_user(**validated_data) #type: ignore

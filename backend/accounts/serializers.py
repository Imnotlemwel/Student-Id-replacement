from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'student_id', 'department', 'password')

    def create(self, validated_data):
        password = validated_data.pop('password')
        return User.objects.create_user(password=password, role=User.Role.PUBLIC, **validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'name',
                  'role', 'student_id', 'department', 'must_change_password')

    def get_fields(self):
        fields = super().get_fields()
        fields['id'].read_only = True
        fields['username'].read_only = True
        fields['role'].read_only = True
        fields['must_change_password'].read_only = True
        return fields

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.role != User.Role.PUBLIC:
            self.fields['student_id'].read_only = True
            self.fields['department'].read_only = True

    def get_name(self, user):
        return user.get_full_name() or user.username


class StaffAccountSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(choices=(
        (User.Role.OSAS, 'OSAS Admin'),
        (User.Role.DEPARTMENT_HEAD, 'Department Head'),
        (User.Role.STUDIO, 'ID Studio'),
    ))

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 'department', 'password')
        extra_kwargs = {'email': {'required': False, 'allow_blank': True}}

    def validate(self, attrs):
        if attrs.get('role') == User.Role.DEPARTMENT_HEAD and not attrs.get('department'):
            raise serializers.ValidationError({'department': 'Choose a department for the Department Head.'})
        validate_password(attrs['password'])
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        validated_data['is_staff'] = validated_data['role'] == User.Role.OSAS
        validated_data['must_change_password'] = True
        return User.objects.create_user(password=password, **validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=12)

    def validate_current_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value

    def validate_new_password(self, value):
        from django.contrib.auth.password_validation import validate_password
        validate_password(value, self.context['request'].user)
        if value == self.initial_data.get('current_password'):
            raise serializers.ValidationError('Choose a password different from your current one.')
        return value

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.must_change_password = False
        user.save(update_fields=['password', 'must_change_password'])
        return user


class PortalTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['name'] = user.get_full_name() or user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'name': self.user.get_full_name() or self.user.username,
            'role': self.user.role,
            'must_change_password': self.user.must_change_password,
        }
        return data


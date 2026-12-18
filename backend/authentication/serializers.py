"""Serializers for user registration, login, profile, sessions, and admin management."""
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import User, UserRole, UserSession


class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "role_display",
            "department",
            "job_title",
            "mfa_enabled",
            "last_login_ip",
            "is_active",
            "is_locked",
            "last_login",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "role",
            "last_login_ip",
            "is_active",
            "is_locked",
            "last_login",
            "created_at",
        ]


class AdminUserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    password = serializers.CharField(write_only=True, required=False, min_length=10)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "role_display",
            "department",
            "job_title",
            "mfa_enabled",
            "is_active",
            "is_locked",
            "failed_login_attempts",
            "last_login",
            "created_at",
            "password",
        ]
        read_only_fields = ["id", "last_login", "created_at"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            validate_password(password, user)
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            validate_password(password, instance)
            instance.set_password(password)
        instance.save()
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=10)
    password_confirm = serializers.CharField(write_only=True, min_length=10)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "department",
            "job_title",
            "password",
            "password_confirm",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        # Enforce least-privilege default role on public registration
        user = User(**validated_data, role=UserRole.VIEWER)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username_or_email = attrs.get("username", "").strip()
        password = attrs.get("password", "")

        # Allow login by username or email
        lookup_username = username_or_email
        if "@" in username_or_email:
            matched = User.objects.filter(email__iexact=username_or_email).first()
            if matched:
                lookup_username = matched.username

        existing_user = User.objects.filter(username=lookup_username).first()
        if existing_user and existing_user.is_locked:
            raise serializers.ValidationError("Account is locked due to security policy.")

        user = authenticate(username=lookup_username, password=password)
        if not user:
            if existing_user:
                existing_user.failed_login_attempts += 1
                if existing_user.failed_login_attempts >= 5:
                    existing_user.is_locked = True
                existing_user.save(update_fields=["failed_login_attempts", "is_locked"])
            raise serializers.ValidationError("Invalid credentials.")

        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")

        user.failed_login_attempts = 0
        user.save(update_fields=["failed_login_attempts"])
        attrs["user"] = user
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=10)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = [
            "id",
            "ip_address",
            "user_agent",
            "device_label",
            "revoked",
            "created_at",
            "last_seen_at",
        ]

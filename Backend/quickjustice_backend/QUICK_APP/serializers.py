from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from .models import Complaint, ContactMessage, Report, News

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('full_name', 'mobile', 'email', 'password')  # Removed 'role' - auto-set to default

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data.get('full_name', ''),
            mobile=validated_data.get('mobile', ''),
            role='investigator'  # Default role for all new users
        )
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.CharField()  # Changed from EmailField to accept any username
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Incorrect Credentials")

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = '__all__'

from .models import ComplaintEvidence

class ComplaintEvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintEvidence
        fields = ('id', 'file', 'uploaded_at')

class ComplaintSerializer(serializers.ModelSerializer):
    report = ReportSerializer(read_only=True)
    evidence_files = ComplaintEvidenceSerializer(many=True, read_only=True)
    incident_time = serializers.TimeField(input_formats=['%I:%M %p', '%H:%M:%S', '%H:%M'], required=False, allow_null=True)

    class Meta:
        model = Complaint
        fields = '__all__'
        read_only_fields = ('user', 'status', 'created_at', 'report', 'tracking_id', 'evidence_files')

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = '__all__'

class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = '__all__'

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('full_name', 'mobile', 'email', 'role')
        read_only_fields = ('email', 'role')

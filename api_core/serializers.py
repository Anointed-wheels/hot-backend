# api_core/serializers.py
from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import HCTIUser, Course

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'title', 'slug', 'description', 'total_weeks', 'is_active']

class UserRegistrationSerializer(serializers.ModelSerializer):
    # 🔒 Fixed the inheritance from models.ModelSerializer to serializers.ModelSerializer
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = HCTIUser
        fields = [
            'id', 'surname', 'firstname', 'lastname', 'email', 'age', 
            'gender', 'marital_status', 'country', 'state', 'town', 
            'password', 'confirm_password'
        ]

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        raw_password = validated_data.pop('password')
        validated_data['password_hash'] = make_password(raw_password)
        
        # Force baseline role security layer
        validated_data['user_type'] = 'student'
        
        return HCTIUser.objects.create(**validated_data)
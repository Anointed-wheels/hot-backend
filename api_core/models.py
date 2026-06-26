# api_core/models.py
import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta

# ==========================================================================
# 📚 1. THE COURSE TRACK MODEL SCHEMA
# ==========================================================================
class Course(models.Model):
    # Secure, unguessable public unique tracking identifier
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField()
    total_weeks = models.PositiveIntegerField(default=16)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==========================================================================
# 👥 2. THE PREMIUM HCTI USER MODEL SCHEMA
# ==========================================================================
# api_core/models.py

class HCTIUser(models.Model):
    GENDER_CHOICES = [('male', 'Male'), ('female', 'Female')]
    MARITAL_CHOICES = [('single', 'Single'), ('married', 'Married')]
    
    # Define system access roles mapping
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('instructor', 'Instructor/Tutor'),
        ('staff', 'Office Staff'),
        ('admin', 'System Administrator'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Required Core Identity Fields
    surname = models.CharField(max_length=100)
    firstname = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(unique=True, db_index=True)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    marital_status = models.CharField(max_length=15, choices=MARITAL_CHOICES, blank=True, null=True)
    
    # Location Matrix Fields
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    town = models.CharField(max_length=100)
    
    # 🌟 ADD THIS SPECIFIC FIELD RIGTH HERE FOR THE SYSTEM ROLES
    user_type = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student', db_index=True)
    
    # Premium Meta-data Fields
    profile_picture = models.ImageField(upload_to='avatars/', blank=True, null=True)
    password_hash = models.CharField(max_length=255)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.surname} {self.firstname} ({self.email})"


# ==========================================================================
# 🔒 3. THE SECURE OTP EMAIL VERIFICATION TOKEN MODEL SCHEMA
# ==========================================================================
class OTPToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Links token to a specific unverified user row instance
    user = models.ForeignKey(HCTIUser, on_delete=models.CASCADE, related_name='otp_tokens')
    token_code = models.CharField(max_length=6, db_index=True) # The 6-digit security sequence
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    # Automatically set an expiration window of 15 minutes upon creation logic
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=15)
        super().save(*args, **kwargs)

    # Security check: Returns True if token is unused and within the valid time frame
    @property
    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at

    def __str__(self):
        return f"OTP for {self.user.email} - Code: {self.token_code}"
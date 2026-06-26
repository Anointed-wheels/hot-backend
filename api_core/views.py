# api_core/views.py
import random
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from django.utils import timezone
from .models import HCTIUser, Course, OTPToken
from .serializers import CourseSerializer, UserRegistrationSerializer

# ==========================================================================
# 🌍 1. DYNAMIC LOCATION MATRIX DATA ENDPOINT
# ==========================================================================
@api_view(['GET'])
def location_matrix_view(request):
    """
    Returns a unified, structural cascading dictionary of countries, states, 
    and towns to dynamically populate frontend select fields.
    """
    locations = {
        "Nigeria": {
            "Oyo": ["Ibadan", "Ogbomoso", "Okeho", "Oyo Town", "Shaki"],
            "Lagos": ["Ikeja", "Lekki", "Surulere", "Badagry"],
            "FCT": ["Garki", "Wuse", "Asokoro"]
        },
        "United Kingdom": {
            "England": ["London", "Manchester", "Birmingham"],
            "Scotland": ["Edinburgh", "Glasgow"]
        }
    }
    return Response(locations, status=status.HTTP_200_OK)


# ==========================================================================
# 👥 2. ACCOUNT CREATION & OTP GENERATION GATEWAY
# ==========================================================================
@api_view(['POST'])
def account_registration_gateway(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user_instance = serializer.save()
        
        # Core Security Routine: Generate an unguessable 6-digit code string
        generated_otp = f"{random.randint(100000, 999999)}"
        
        # Write the tracking token record into the database mapped to this user instance
        OTPToken.objects.create(user=user_instance, token_code=generated_otp)
        
        # SIMULATION NOTE: In full staging, we interface this code line directly with an 
        # SMTP email server module to dispatch the code to the student's actual inbox inbox terminal.
        print(f"📡 [EMAIL ENGINE SIMULATION LOG] -> Target: {user_instance.email} | Secure OTP Token: {generated_otp}")
        
        return Response({
            "success": True,
            "message": "Security token initialized. Verification code forwarded.",
            "user_id": str(user_instance.id)
        }, status=status.HTTP_201_CREATED)
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==========================================================================
# 🔒 3. EMAIL TOKEN ACTIVATION VERIFICATION VERIFIER
# ==========================================================================
@api_view(['POST'])
def verify_email_token_endpoint(request):
    user_id = request.data.get('user_id')
    entered_otp = request.data.get('token_code')

    try:
        user = HCTIUser.objects.get(id=user_id)
        # Fetch the newest active token row matching this user index
        token_record = OTPToken.objects.filter(user=user, token_code=entered_otp, is_used=False).latest('created_at')
        
        if token_record.is_valid:
            token_record.is_used = True
            token_record.save()
            
            user.is_verified = True
            user.save()
            
            return Response({
                "verified": True,
                "message": "Account successfully activated onto the HCTI network layers.",
                "user_type": user.user_type
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Security validation failure: Expired or inactive token."}, status=status.HTTP_400_BAD_REQUEST)
            
    except (HCTIUser.DoesNotExist, OTPToken.DoesNotExist):
        return Response({"error": "Invalid payload validation mapping parameters requested."}, status=status.HTTP_404_NOT_FOUND)


# ==========================================================================
# 🔑 4. SECURE USER AUTHENTICATION & ROLE MANAGEMENT VIEW
# ==========================================================================
@api_view(['POST'])
def secure_login_endpoint(request):
    email = request.data.get('email')
    password = request.data.get('password')

    try:
        user = HCTIUser.objects.get(email=email)
        
        if not user.is_verified:
            return Response({"error": "Account not verified. Check email for security token."}, status=status.HTTP_403_FORBIDDEN)
            
        # Compare raw entry string against encrypted cryptographic hash string in database
        if check_password(password, user.password_hash):
            return Response({
                "authenticated": True,
                "token": "simulated-jwt-web-token-string", # Secure connection placeholder
                "user_type": user.user_type, # Flags if they are student, admin, instructor, or staff
                "display_name": f"{user.firstname} {user.surname}"
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Invalid authentication credential inputs."}, status=status.HTTP_401_UNAUTHORIZED)
            
    except HCTIUser.DoesNotExist:
        return Response({"error": "Invalid authentication credential inputs."}, status=status.HTTP_401_UNAUTHORIZED)
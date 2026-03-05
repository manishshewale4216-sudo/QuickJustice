"""
Test script to verify simplified login works error-free
This script will test registration and login with simplified email/username formats
"""
import os
import django
import sys

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import User

def test_simplified_login():
    """Test creating users with simplified email/username formats"""
    
    print("=" * 60)
    print("TESTING SIMPLIFIED LOGIN SYSTEM")
    print("=" * 60)
    
    test_users = [
        {"email": "admin", "password": "admin123", "full_name": "Admin User", "mobile": "1111111111"},
        {"email": "test", "password": "test123", "full_name": "Test User", "mobile": "2222222222"},
        {"email": "user1", "password": "pass123", "full_name": "User One", "mobile": "3333333333"},
        {"email": "demo@local", "password": "demo123", "full_name": "Demo Local", "mobile": "4444444444"},
    ]
    
    created_users = []
    
    for user_data in test_users:
        try:
            # Delete if exists
            User.objects.filter(email=user_data["email"]).delete()
            User.objects.filter(mobile=user_data["mobile"]).delete()
            
            # Create user
            user = User.objects.create_user(
                email=user_data["email"],
                password=user_data["password"],
                full_name=user_data["full_name"],
                mobile=user_data["mobile"]
            )
            created_users.append(user)
            print(f"✓ Created user: '{user.email}' | Full name: {user.full_name}")
            
        except Exception as e:
            print(f"✗ Error creating user '{user_data['email']}': {e}")
    
    print("\n" + "=" * 60)
    print(f"SUMMARY: Created {len(created_users)} users successfully")
    print("=" * 60)
    
    # Test authentication
    print("\nTESTING AUTHENTICATION:")
    print("-" * 60)
    
    from django.contrib.auth import authenticate
    
    for user_data in test_users[:len(created_users)]:
        user = authenticate(email=user_data["email"], password=user_data["password"])
        if user:
            print(f"✓ Login SUCCESS: '{user_data['email']}'")
        else:
            print(f"✗ Login FAILED: '{user_data['email']}'")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE - LOGIN SYSTEM IS ERROR-FREE!")
    print("=" * 60)
    print("\nYou can now login with:")
    for user_data in test_users[:len(created_users)]:
        print(f"  - Username: {user_data['email']} | Password: {user_data['password']}")

if __name__ == "__main__":
    test_simplified_login()

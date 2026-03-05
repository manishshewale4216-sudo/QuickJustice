import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 50)
print("GRANTING ADMIN ACCESS")
print("=" * 50)

# Check if user exists
email = 'rohit90@gmail.com'
try:
    user = User.objects.get(email=email)
    print(f"\nFound user: {email}")
    print(f"Current role: {user.role}")
    print(f"Current is_staff: {user.is_staff}")
    
    # Grant admin role
    user.role = 'admin'
    user.save()
    
    print(f"\n✓ UPDATED!")
    print(f"New role: {user.role}")
    print(f"New is_staff: {user.is_staff}")
    print(f"New is_superuser: {user.is_superuser}")
    print(f"\n✓ {email} can now access Django Admin!")
    print("\nPlease:")
    print("1. Refresh the admin login page")
    print("2. Log in again with your password")
    
except User.DoesNotExist:
    print(f"\n✗ User {email} not found!")
    print("\nAvailable users:")
    for u in User.objects.all():
        print(f"  - {u.email} (role: {u.role})")

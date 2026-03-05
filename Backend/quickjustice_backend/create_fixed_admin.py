import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 60)
print("CREATING DEDICATED ADMIN USER FOR DJANGO ADMIN")
print("=" * 60)

# Admin credentials
ADMIN_EMAIL = 'admin@quickjustice.com'
ADMIN_PASSWORD = 'admin123'  # Change this to a strong password
ADMIN_NAME = 'System Administrator'
ADMIN_MOBILE = '9999999999'

# Check if admin already exists
if User.objects.filter(email=ADMIN_EMAIL).exists():
    print(f"\n⚠ Admin user '{ADMIN_EMAIL}' already exists!")
    admin = User.objects.get(email=ADMIN_EMAIL)
    
    # Update password and ensure admin role
    admin.set_password(ADMIN_PASSWORD)
    admin.role = 'admin'
    admin.full_name = ADMIN_NAME
    admin.save()
    
    print(f"✓ Updated existing admin user")
else:
    # Create new admin user
    admin = User.objects.create_user(
        email=ADMIN_EMAIL,
        password=ADMIN_PASSWORD,
        full_name=ADMIN_NAME,
        mobile=ADMIN_MOBILE,
        role='admin'
    )
    print(f"\n✓ Created new admin user!")

print("\n" + "=" * 60)
print("ADMIN CREDENTIALS")
print("=" * 60)
print(f"Email:    {ADMIN_EMAIL}")
print(f"Password: {ADMIN_PASSWORD}")
print(f"Role:     {admin.role}")
print(f"is_staff: {admin.is_staff}")
print("=" * 60)

print("\n✅ ADMIN USER IS READY!")
print("\nDjango Admin Login URL:")
print("http://127.0.0.1:8000/admin/")
print("\nUse the credentials above to log in.")
print("\n⚠ IMPORTANT: Change the password after first login for security!")

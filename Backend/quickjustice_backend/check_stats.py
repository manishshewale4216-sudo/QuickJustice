
import os
import django
import sys

# Add project root to path
sys.path.append(r'c:\Users\Asus\OneDrive\Desktop\project vs\Backend\quickjustice_backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import Complaint, User

print(f"Total Complaints: {Complaint.objects.count()}")

for user in User.objects.all():
    count = Complaint.objects.filter(user=user).count()
    print(f"User: {user.email} (Role: {user.role}) - Complaints: {count}")

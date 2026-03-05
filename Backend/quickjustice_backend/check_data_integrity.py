import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import User, Complaint

def check_data():
    user_count = User.objects.count()
    complaint_count = Complaint.objects.count()
    
    print(f"Total Users: {user_count}")
    print(f"Total Complaints: {complaint_count}")
    
    print("\n--- Users ---")
    for u in User.objects.all()[:5]:
        print(f"- {u.email} (Role: {u.role}, Superuser: {u.is_superuser})")

    print("\n--- Recent Complaints ---")
    for c in Complaint.objects.all()[:5]:
        print(f"- {c.category} by {c.user.email} (Status: {c.status})")

if __name__ == '__main__':
    check_data()

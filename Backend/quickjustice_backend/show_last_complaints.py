import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()
from QUICK_APP.models import Complaint

print("Fetching last 2 complaints...")
complaints = Complaint.objects.all().order_by('-created_at')[:2]

if not complaints:
    print("No complaints found in the database.")
else:
    print(f"Found {len(complaints)} complaints:\n")
    for i, c in enumerate(complaints, 1):
        print(f"--- Complaint {i} ---")
        print(f"User: {c.user.email}")
        print(f"Category: {c.category}")
        print(f"Status: {c.status}")
        print(f"Email Delivered: {c.email_status}")
        print(f"Email Sent At: {c.last_email_sent_at}")
        print("-" * 20)

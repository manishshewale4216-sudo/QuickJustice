
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import User, Complaint

def check_users():
    print("--- Checking Users ---")
    for u in User.objects.all():
        print(f"ID: {u.id} | Email/Username: '{u.email}' | Mobile: {u.mobile}")


    with open("debug_output.txt", "w") as f:
        try:
            from QUICK_APP.models import Complaint
            c = Complaint.objects.get(id=41)
            f.write(f"Complaint ID: {c.id}\n")
            f.write(f"Complainant Email (field): '{c.complainant_email}'\n")
            f.write(f"User Email (from account): '{c.user.email}'\n")
            f.write(f"Recipient used by logic: '{c.complainant_email or c.user.email}'\n")
            if c.report:
                f.write(f"Report: Yes, ID: {c.report.id}\n")
                f.write(f"Legal Letter Length: {len(c.report.legal_letter) if c.report.legal_letter else 0}\n")
            else:
                f.write("Report: None\n")
        except Exception as e:
            f.write(f"Error: {e}\n")

if __name__ == "__main__":
    check_users()

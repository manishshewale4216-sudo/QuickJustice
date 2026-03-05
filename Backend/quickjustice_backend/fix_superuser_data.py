import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import User

def fix_superusers():
    print("Fixing superuser statuses...")
    admins = User.objects.filter(role='admin')
    count = 0
    for user in admins:
        # We need to force update is_superuser because it might currently be False in DB
        # after the migration
        print(f"Updating {user.email}...")
        user.is_superuser = True
        user.save()
        count += 1
    print(f"Updated {count} admin users to superusers.")

if __name__ == '__main__':
    fix_superusers()

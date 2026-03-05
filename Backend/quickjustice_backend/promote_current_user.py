import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
email = 'hj968485@gmail.com'

try:
    user = User.objects.get(email=email)
    # user.is_staff is a property, do not set it. 
    # It returns True if role == 'admin'
    user.role = 'admin'
    user.is_superuser = True
    user.save()
    print(f"Successfully promoted {email} to admin/superuser.")
except User.DoesNotExist:
    print(f"User {email} not found.")
except Exception as e:
    print(f"Error: {e}")

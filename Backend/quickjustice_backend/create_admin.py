import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

email = 'admin@quickjustice.com'
password = 'admin123'
full_name = 'System Admin'
mobile = '9999999999'

if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(
        email=email,
        password=password,
        full_name=full_name,
        mobile=mobile
    )
    print(f"Superuser created successfully!\nEmail: {email}\nPassword: {password}")
else:
    print("Superuser already exists.")

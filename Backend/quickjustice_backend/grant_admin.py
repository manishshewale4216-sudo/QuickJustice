from django.contrib.auth import get_user_model
User = get_user_model()

# Update rohit90@gmail.com to admin
try:
    user = User.objects.get(email='rohit90@gmail.com')
    user.role = 'admin'
    user.save()
    print('SUCCESS: rohit90@gmail.com is now an admin')
    print(f'Role: {user.role}, is_staff: {user.is_staff}, is_superuser: {user.is_superuser}')
except User.DoesNotExist:
    print('User rohit90@gmail.com not found. Available users:')
    for u in User.objects.all():
        print(f'  - {u.email} (role: {u.role})')

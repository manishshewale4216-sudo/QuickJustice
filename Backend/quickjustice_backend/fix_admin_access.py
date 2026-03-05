#!/usr/bin/env python
"""
Fix admin access by granting admin role to a user
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def grant_admin_access(email):
    """Grant admin role to a user"""
    try:
        user = User.objects.get(email=email)
        user.role = 'admin'
        user.save()
        print(f"✓ Admin access granted to {email}")
        print(f"  Role: {user.role}")
        print(f"  is_staff: {user.is_staff}")
        print(f"  is_superuser: {user.is_superuser}")
        return True
    except User.DoesNotExist:
        print(f"✗ User with email {email} not found")
        return False

def list_all_users():
    """List all users with their roles"""
    users = User.objects.all()
    print("\n=== ALL USERS ===")
    for user in users:
        print(f"ID: {user.id} | Email: {user.email} | Role: {user.role} | is_staff: {user.is_staff}")
    print()

if __name__ == '__main__':
    # List all users first
    list_all_users()
    
    # Grant admin access to rohit90@gmail.com
    print("Granting admin access to rohit90@gmail.com...")
    grant_admin_access('rohit90@gmail.com')
    
    print("\n=== UPDATED USER LIST ===")
    list_all_users()
    
    print("\n✓ Done! You can now access Django admin with rohit90@gmail.com")
    print("Please refresh the admin page and try logging in again.")

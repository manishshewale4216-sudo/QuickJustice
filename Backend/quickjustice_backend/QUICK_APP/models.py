from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
import os
import uuid

def evidence_upload_path(instance, filename):
    """Generate a safe upload path for evidence files (Windows compatible)"""
    # Get file extension
    ext = os.path.splitext(filename)[1]
    # Create a safe filename using timestamp (no colons)
    timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
    safe_filename = f"evidence_{timestamp}_{instance.id or 'new'}{ext}"
    return os.path.join('evidence', safe_filename)

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email/Username is required')
        # Don't normalize - accept any string as username
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    full_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15, unique=True)
    email = models.CharField(max_length=255, unique=True)  # Changed from EmailField to accept any username
    role = models.CharField(max_length=20, choices=[('admin','Admin'),('investigator','Investigator')], default='investigator')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Email notification tracking
    last_email_status = models.BooleanField(default=None, null=True, blank=True, help_text="True if last email sent successfully, False if failed, None if no email sent yet")
    last_email_sent_at = models.DateTimeField(null=True, blank=True, help_text="When was the last email sent to this user")


    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name', 'mobile']

    objects = UserManager()

    def __str__(self):
        return self.email

    @property
    def is_staff(self):
        return self.role == 'admin'

    @property
    def is_active(self):
        return True

class Complaint(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('analyzing', 'Analyzing'),
        ('completed', 'Completed'),
    )
    tracking_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Complainant details (from form submission)
    complainant_name = models.CharField(max_length=200, blank=True, null=True)
    complainant_email = models.EmailField(blank=True, null=True)
    complainant_mobile = models.CharField(max_length=20, blank=True, null=True)
    
    # Address Information (for legal jurisdiction)
    complainant_city = models.CharField(max_length=100, blank=True, null=True)
    complainant_state = models.CharField(max_length=100, blank=True, null=True)
    complainant_pincode = models.CharField(max_length=6, blank=True, null=True)
    
    # Complaint details
    category = models.CharField(max_length=100)
    description = models.TextField()
    evidence_file = models.FileField(upload_to=evidence_upload_path, null=True, blank=True)
    incident_date = models.DateField(null=True, blank=True)
    
    # Enhanced Incident Details
    incident_time = models.TimeField(blank=True, null=True, help_text="Time when crime occurred")
    platform_name = models.CharField(max_length=200, blank=True, null=True, help_text="Platform/Website where crime occurred")
    amount_lost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text="Amount lost in fraud cases")
    
    # Suspect Information
    suspect_name = models.CharField(max_length=200, blank=True, null=True, help_text="Name of suspect if known")
    suspect_contact = models.CharField(max_length=200, blank=True, null=True, help_text="Phone/Email/Social media of suspect")
    suspect_account_details = models.TextField(blank=True, null=True, help_text="Bank/UPI/Payment details of suspect")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Email Tracking
    email_status = models.BooleanField(default=None, null=True, blank=True, help_text="Status of the report email")
    last_email_sent_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.category}"

class ComplaintEvidence(models.Model):
    complaint = models.ForeignKey(Complaint, related_name='evidence_files', on_delete=models.CASCADE)
    file = models.FileField(upload_to=evidence_upload_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evidence for Complaint #{self.complaint.id}"

class Report(models.Model):
    complaint = models.OneToOneField(Complaint, on_delete=models.CASCADE, related_name='report')
    analysis_result = models.TextField()
    recommended_charges = models.TextField(null=True, blank=True)
    legal_letter = models.TextField(null=True, blank=True)  # Formatted legal complaint letter
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for Complaint #{self.complaint.id}"

class News(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    source = models.CharField(max_length=255, blank=True, null=True, help_text="e.g., RBI, Cyber Cell, News Agency")
    url = models.URLField(blank=True, null=True, help_text="Link to read more")
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.message[:20]}"

class AppRating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5, help_text="Rating from 1 to 5")
    feedback = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.full_name} - {self.rating} Stars"

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.authentication import SessionAuthentication
from django.contrib.auth import login
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .serializers import UserRegistrationSerializer, LoginSerializer, ComplaintSerializer, ContactMessageSerializer, UserProfileSerializer, NewsSerializer
from .models import Complaint, ContactMessage, Report, News
from . import ai_service
from rest_framework.exceptions import ValidationError

class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return  # To not perform the csrf check previously happening

class HomeAPI(APIView):
    """Home API endpoint - provides API information"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        return Response({
            "message": "QuickJustice - AI-Powered Cyber Crime Investigation System",
            "version": "1.0",
            "status": "running",
            "frontend_location": "file:///c:/Users/Asus/OneDrive/Desktop/project%20vs/quickjustice-frontend/index.html",
            "instructions": "This is the backend API server. To access the web application, open the frontend HTML files in your browser.",
            "available_endpoints": {
                "authentication": [
                    "POST /api/auth/register/ - Register new user",
                    "POST /api/auth/login/ - User login",
                    "POST /api/auth/logout/ - User logout"
                ],
                "complaints": [
                    "GET/POST /api/complaints/ - List or create complaints",
                    "GET/PUT/DELETE /api/complaints/<id>/ - Manage specific complaint"
                ],
                "reports": [
                    "GET /api/reports/ - Get all reports with AI analysis"
                ],
                "user_management": [
                    "GET /api/users/ - List all users",
                    "DELETE /api/users/<id>/delete/ - Delete a user",
                    "GET /api/profile/ - Get user profile",
                    "GET /api/email-status/ - Check email delivery status"
                ],
                "dashboard": [
                    "GET /api/dashboard/stats/ - Get complaint statistics"
                ],
                "admin": [
                    "GET /admin/ - Django admin panel"
                ],
                "news": [
                    "GET /api/news/ - Get latest cyber crime alerts"
                ]
            }
        })

@method_decorator(csrf_exempt, name='dispatch')
class RegisterAPI(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except ValidationError as e:
            # Return validation errors with 400 status
            return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            # Catch database errors (e.g., duplicate mobile/email)
            error_msg = str(e)
            if 'UNIQUE constraint failed' in error_msg or 'duplicate key' in error_msg.lower():
                if 'mobile' in error_msg:
                    return Response({"mobile": ["This mobile number is already registered."]}, status=status.HTTP_400_BAD_REQUEST)
                elif 'email' in error_msg:
                    return Response({"email": ["This email is already registered."]}, status=status.HTTP_400_BAD_REQUEST)
            return Response({"error": error_msg}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@method_decorator(csrf_exempt, name='dispatch')
class LoginAPI(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            login(request, user)
            # In a real token-based system you'd return a token here. 
            # For session auth + API, we just need to know it succeeded.
            return Response({"message": "Login successful", "role": user.role, "email": user.email})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@method_decorator(csrf_exempt, name='dispatch')
class ComplaintListCreateAPI(generics.ListCreateAPIView):
    serializer_class = ComplaintSerializer
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        print("=== COMPLAINT SUBMISSION RECEIVED ===")
        print(f"Request data: {request.data}")
        print(f"User authenticated: {request.user.is_authenticated}")
        
        try:
            user = request.user
            print(f"Using authenticated user: {user.email}")
            
            # Create complaint
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            complaint = serializer.save(user=user)
            print(f"Complaint created: ID={complaint.id}")

            # Handle multiple evidence files
            evidence_files = request.FILES.getlist('evidence_files')
            if evidence_files:
                from .models import ComplaintEvidence
                for f in evidence_files:
                    ComplaintEvidence.objects.create(complaint=complaint, file=f)
                print(f"Saved {len(evidence_files)} evidence files for Complaint #{complaint.id}")
                
            # Trigger AI Analysis
            try:
                result = ai_service.generate_legal_report(complaint.description, complaint)
                report = Report.objects.create(
                    complaint=complaint,
                    analysis_result=result.get('analysis_result', ''),
                    recommended_charges=result.get('recommended_charges', ''),
                    legal_letter=result.get('legal_letter', '')
                )
                complaint.status = 'completed'
                complaint.save()
                print(f"AI Report generated: {report.id}")

                # --- SEND EMAIL NOTIFICATION WITH PDF ATTACHMENT ---
                try:
                    from django.core.mail import EmailMessage
                    from django.conf import settings
                    from django.utils import timezone
                    from .pdf_generator import generate_legal_report_pdf
                    
                    # Use email from form, fallback to account email
                    recipient_email = complaint.complainant_email or user.email
                    
                    subject = f"Complaint Registered & Analyzed - ID #{complaint.tracking_id}"
                    message = f"""
Dear {complaint.complainant_name or 'User'},

Your complaint (ID: {complaint.tracking_id}) regarding '{complaint.category}' has been successfully filed and analyzed by our AI-powered legal system.

IMPORTANT: Please find attached your professional legal complaint letter in PDF format. This AI-generated document includes:
- Complete case analysis
- Applicable cyber law sections  
- Recommended legal actions
- Ready for submission to authorities

Complaint Summary:
- Complaint ID: {complaint.tracking_id}
- Category: {complaint.category}
- Filed Date: {complaint.created_at.strftime('%Y-%m-%d')}
- Status: {complaint.status.title()}

You can also view the full analysis on your dashboard:
http://127.0.0.1:5500/quickjustice-frontend/AI%20analysis.html

Thank you for using QuickJustice AI Legal System.

Best Regards,
QuickJustice Team
                    """
                    
                    # Create email with attachment support
                    email = EmailMessage(
                        subject=subject,
                        body=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        to=[recipient_email],
                    )
                    
                    # Generate PDF and attach it
                    try:
                        pdf_buffer = generate_legal_report_pdf(complaint, result.get('legal_letter', ''))
                        email.attach(
                            filename=f'Legal_Report_Complaint_{complaint.tracking_id}.pdf',
                            content=pdf_buffer.read(),
                            mimetype='application/pdf'
                        )
                        print(f"✓ PDF legal report generated and attached for complaint #{complaint.id}")
                    except Exception as pdf_err:
                        print(f"⚠ PDF generation failed: {pdf_err}. Email will be sent without attachment.")
                    
                    # Send email
                    email.send(fail_silently=False)
                    print(f"✓ Email with PDF attachment sent successfully to {recipient_email}")
                    
                    # Update COMPLAINT email status - SUCCESS
                    complaint.email_status = True
                    complaint.last_email_sent_at = timezone.now()
                    complaint.save(update_fields=['email_status', 'last_email_sent_at'])
                    
                    # Update user's email status (legacy support/optional)
                    user.last_email_status = True
                    user.last_email_sent_at = timezone.now()
                    user.save(update_fields=['last_email_status', 'last_email_sent_at'])
                    
                except Exception as email_err:
                    print(f"✗ Failed to send email: {email_err}")
                    
                    # Update COMPLAINT email status - FAILED
                    complaint.email_status = False
                    complaint.last_email_sent_at = timezone.now()
                    complaint.save(update_fields=['email_status', 'last_email_sent_at'])

                    # Update user's email status - FAILED
                    user.last_email_status = False
                    user.last_email_sent_at = timezone.now()
                    user.save(update_fields=['last_email_status', 'last_email_sent_at'])
                # -------------------------------

            except Exception as e:
                print(f"AI Generation Failed: {e}")
                complaint.status = 'pending'
                complaint.save()
            
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

        except ValidationError as e:
            print(f"Validation Error: {e.detail}")
            return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            print(f"ERROR creating complaint: {e}")
            import traceback
            traceback.print_exc()
            return Response(
                {"error": str(e), "detail": "Failed to create complaint. Check server logs."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class ComplaintDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)

class DashboardStatsAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Show session-wise stats for the logged-in user
        user = request.user
        total = Complaint.objects.filter(user=user).count()
        pending = Complaint.objects.filter(user=user, status='pending').count()
        completed = Complaint.objects.filter(user=user, status='completed').count()

        return Response({
            "total_complaints": total,
            "pending_count": pending,
            "generated_reports": completed
        })

@method_decorator(csrf_exempt, name='dispatch')
class NewsListAPI(generics.ListAPIView):
    """
    Public API to get latest cyber crime news/alerts
    """
    queryset = News.objects.all()
    serializer_class = NewsSerializer
    permission_classes = [permissions.AllowAny]  # Publicly accessible

# New Reports API that returns complaints with their reports
class ReportsListAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
        
        # Serialize with nested report data
        serializer = ComplaintSerializer(complaints, many=True)
        
        print(f"ReportsListAPI: Returning {len(complaints)} complaints")
        return Response(serializer.data)

@method_decorator(csrf_exempt, name='dispatch')
class UsersListAPI(APIView):
    """
    GET: Retrieve all registered users with complaint counts and email status
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        from django.contrib.auth import get_user_model
        from django.db.models import Count
        
        User = get_user_model()
        
        # Get all users with complaint count
        users_qs = User.objects.annotate(
            complaint_count=Count('complaint')
        ).order_by('-date_joined')
        
        # Build response manually because is_active is a @property
        users_list = []
        for user in users_qs:
            users_list.append({
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'mobile': user.mobile,
                'is_active': user.is_active,  # Property
                'date_joined': user.created_at,  # Use created_at instead
                'complaint_count': user.complaint_count,
                'last_email_status': user.last_email_status,
                'last_email_sent_at': user.last_email_sent_at
            })
        
        return Response(users_list)

class ContactMessageAPI(generics.CreateAPIView):
    serializer_class = ContactMessageSerializer
    permission_classes = [permissions.AllowAny]

class UserProfileAPI(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

@method_decorator(csrf_exempt, name='dispatch')
class LogoutAPI(APIView):
    permission_classes = [permissions.AllowAny]  # Changed from IsAuthenticated

    def post(self, request):
        from django.contrib.auth import logout
        logout(request)
        return Response({"message": "Logged out successfully"})

class ReportListAPI(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Get all complaints with reports for the current user
        complaints = Complaint.objects.filter(user=request.user).prefetch_related('report')
        
        data = []
        for complaint in complaints:
            complaint_data = {
                'id': complaint.id,
                'category': complaint.category,
                'description': complaint.description,
                'status': complaint.status,
                'created_at': complaint.created_at,
                'incident_date': complaint.incident_date,
                'evidence_file': complaint.evidence_file.url if complaint.evidence_file else None,
            }
            
            # Add report data if it exists
            if hasattr(complaint, 'report'):
                complaint_data['report'] = {
                    'analysis_result': complaint.report.analysis_result,
                    'recommended_charges': complaint.report.recommended_charges,
                    'created_at': complaint.report.created_at,
                }
            else:
                complaint_data['report'] = None
                
            data.append(complaint_data)
        
        return Response(data)



@method_decorator(csrf_exempt, name='dispatch')
class EmailStatusAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from django.contrib.auth import get_user_model
        from django.db.models import Count
        User = get_user_model()
        # Stats based on Complaints now
        stats = {
            'total_users': User.objects.count(),
            'emails_sent_success': Complaint.objects.filter(email_status=True).count(),
            'emails_sent_failed': Complaint.objects.filter(email_status=False).count(),
        }
        
        total_attempts = stats['emails_sent_success'] + stats['emails_sent_failed']
        stats['success_rate'] = round((stats['emails_sent_success'] / total_attempts * 100), 1) if total_attempts > 0 else 0

        # Build list of complaints for the table
        if request.user.is_staff:
             # Admin sees all complaints
             complaints_qs = Complaint.objects.all().order_by('-created_at')
        else:
             # Users see their own
             complaints_qs = Complaint.objects.filter(user=request.user).order_by('-created_at')

        complaints_list = []
        for comp in complaints_qs:
            complaints_list.append({
                'complaint_id': comp.id,
                'tracking_id': str(comp.tracking_id),
                'user_full_name': comp.user.full_name,
                'user_email': comp.user.email,
                'category': comp.category,
                'email_status': comp.email_status,
                'last_email_sent_at': comp.last_email_sent_at
            })
            
        return Response({
            'statistics': stats,
            'complaints': complaints_list 
        })


@method_decorator(csrf_exempt, name='dispatch')
class SendReportEmailAPI(APIView):
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, complaint_id):
        # Imports outside try to ensure availability in except
        from django.core.mail import EmailMessage
        from django.utils import timezone
        
        user = None
        try:
            # Lazy import for pdf_generator to catch import errors gracefully
            import_error_msg = None
            try:
                from .pdf_generator import generate_legal_report_pdf
            except ImportError as ie:
                import_error_msg = str(ie)
                print(f"Warning: Could not import pdf_generator: {ie}")
                generate_legal_report_pdf = None

            complaint = Complaint.objects.get(id=complaint_id)
            if complaint.user != request.user and not request.user.is_staff:
                return Response({'error': 'Unauthorized'}, status=403)
            user = complaint.user
            report = Report.objects.filter(complaint=complaint).first()
            
            if not report:
                return Response({'error': 'No report found for this complaint'}, status=400)
            
            # Validate that the report is complete with all required data
            if not report.analysis_result or not report.legal_letter:
                return Response({
                    'error': 'Report is incomplete. AI analysis must be completed before sending email.',
                    'details': 'Please wait for the AI analysis to finish processing.'
                }, status=400)
            
            # Check if the report has meaningful content (not just error messages)
            if len(report.analysis_result.strip()) < 50 or len(report.legal_letter.strip()) < 100:
                return Response({
                    'error': 'Report content is insufficient for email delivery.',
                    'details': 'The AI analysis did not generate complete results.'
                }, status=400)
            
            # Ensure complaint status is not 'failed'
            if complaint.status == 'failed':
                return Response({
                    'error': 'Cannot send email for failed complaints.',
                    'details': 'This complaint did not process successfully.'
                }, status=400)
            
            recipient_email = complaint.complainant_email or user.email
            if not recipient_email:
                 return Response({'error': 'No recipient email found'}, status=400)

            subject = f'Legal Report - Complaint ID #{complaint.tracking_id}'
            message = f'''Dear {complaint.complainant_name or 'User'},\n\nPlease find attached your AI-generated legal report for complaint ID #{complaint.tracking_id}.\n\nComplaint Details:\n- Category: {complaint.category}\n- Filed Date: {complaint.created_at.strftime('%Y-%m-%d')}\n- Status: {complaint.status.title()}\n\nThis professional PDF document is ready for submission to authorities.\n\nBest Regards,\nQuickJustice Team'''
            
            from django.conf import settings
            email = EmailMessage(subject=subject, body=message, from_email=settings.DEFAULT_FROM_EMAIL, to=[recipient_email])
            
            # --- DEBUG LOGGING START ---
            with open("email_debug.txt", "a") as f:
                f.write(f"\n\n--- Email Request for Complaint {complaint_id} at {timezone.now()} ---\n")
                
                # Check Imports
                if generate_legal_report_pdf:
                    f.write("Import: pdf_generator imported successfully.\n")
                else:
                    f.write(f"Import: pdf_generator was None (ImportError happened).\nError: {import_error_msg}\n")
                    import sys
                    f.write(f"sys.path: {sys.path}\n")

                if report:
                    f.write(f"Report: Found. Legal Letter Length: {len(report.legal_letter) if report.legal_letter else 0}\n")
                else:
                    f.write("Report: NOT FOUND.\n")

                # PDF Attachment Logic
                if generate_legal_report_pdf:
                    try:
                        legal_content = report.legal_letter or "Legal analysis not available."
                        f.write(f"Generating PDF with content length: {len(legal_content)}\n")
                        
                        pdf_buffer = generate_legal_report_pdf(complaint, legal_content)
                        pdf_bytes = pdf_buffer.getvalue()
                        f.write(f"PDF Generated. Size: {len(pdf_bytes)} bytes.\n")
                        
                        if len(pdf_bytes) > 0:
                            email.attach(filename=f'Legal_Report_Complaint_{complaint.id}.pdf', content=pdf_bytes, mimetype='application/pdf')
                            f.write("Attachment added to email object.\n")
                        else:
                            f.write("PDF bytes were empty! Not attaching.\n")
                            
                    except Exception as pdf_err:
                        f.write(f"PDF Generation/Attachment FAILED: {pdf_err}\n")
                        import traceback
                        f.write(traceback.format_exc())
                else:
                    f.write("Skipping PDF generation because import failed.\n")
                
                f.write("Sending email now...\n")
                email.send(fail_silently=False)
                f.write("Email sent command executed.\n")
            # --- DEBUG LOGGING END ---
            
            # Update User Stats (Safe)
            try:
                user.last_email_status = True
                user.last_email_sent_at = timezone.now()
                user.save(update_fields=['last_email_status', 'last_email_sent_at'])
            except Exception as stats_err:
                print(f"Warning: Failed to update user email stats: {stats_err}")

            return Response({'success': True, 'message': f'Email sent successfully to {recipient_email}'})

        except Complaint.DoesNotExist:
            return Response({'error': 'Complaint not found'}, status=404)
        except Exception as e:
            # Comprehensive Error Logging
            print(f"Error in SendReportEmailAPI: {e}")
            import traceback
            traceback.print_exc()
            
            # Attempt to update user failure status safely
            if user:
                try:
                    user.last_email_status = False
                    user.last_email_sent_at = timezone.now()
                    user.save(update_fields=['last_email_status', 'last_email_sent_at'])
                except Exception:
                    pass # Ignore stats update errors during exception handling
            
            return Response({'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class DeleteUserAPI(APIView):
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [permissions.IsAdminUser]

    def delete(self, request, user_id):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            user = User.objects.get(id=user_id)
            username = user.email
            # Delete user (cascade will delete complaints and reports)
            user.delete()
            print(f' User deleted: {username} (ID: {user_id})')
            return Response({'success': True, 'message': f'User {username} deleted successfully'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        except Exception as e:
            print(f' Error deleting user: {e}')
            return Response({'error': str(e)}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class ChangePasswordAPI(APIView):
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')

        if not user.check_password(current_password):
            return Response({'current_password': ['Wrong password.']}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        # Keep user logged in after password change
        login(request, user)
        return Response({'success': True, 'message': 'Password updated successfully'})

@method_decorator(csrf_exempt, name='dispatch')
class DeleteAccountAPI(APIView):
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        user = request.user
        try:
            user.delete()
            return Response({'success': True, 'message': 'Account deleted successfully'})
        except Exception as e:
            return Response({'error': str(e)}, status=500)

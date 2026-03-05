
@method_decorator(csrf_exempt, name='dispatch')
class EmailStatusAPI(APIView):
    """
    GET: Email delivery statistics and status
    """
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    @method_decorator(csrf_exempt, name='dispatch')
    def get(self, request):
        from .models import Complaint, User
        from django.db.models import Count, Q

        # Get overall statistics
        total_users = User.objects.count()
        
        # Calculate email stats based on Complaints
        total_emails_sent = Complaint.objects.filter(email_status=True).count()
        total_emails_failed = Complaint.objects.filter(email_status=False).count()
        total_attempts = total_emails_sent + total_emails_failed
        
        success_rate = 0
        if total_attempts > 0:
            success_rate = round((total_emails_sent / total_attempts) * 100, 1)

        # Get list of complaints with email status
        # Order by most recent email sent, or creation date if not sent
        complaints_qs = Complaint.objects.all().select_related('user').order_by('-last_email_sent_at', '-created_at')
        
        complaints_list = []
        for comp in complaints_qs:
            complaints_list.append({
                'complaint_id': comp.tracking_id,
                'category': comp.category,
                'user_email': comp.user.email,
                'user_id': comp.user.id,
                'email_status': comp.email_status,
                'last_email_sent_at': comp.last_email_sent_at,
                'status': comp.status
            })
        
        return Response({
            'statistics': {
                'total_users': total_users,
                'emails_sent_success': total_emails_sent,
                'emails_sent_failed': total_emails_failed,
                'success_rate': success_rate
            },
            'complaints': complaints_list
        })

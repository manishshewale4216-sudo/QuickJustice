from django.urls import path
from .views import (HomeAPI, RegisterAPI, LoginAPI, ComplaintListCreateAPI, ComplaintDetailAPI, 
                    DashboardStatsAPI, ContactMessageAPI, UserProfileAPI, LogoutAPI, 
                    ReportsListAPI, UsersListAPI, EmailStatusAPI, SendReportEmailAPI, DeleteUserAPI, NewsListAPI,
                    ChangePasswordAPI, DeleteAccountAPI)
from .views_rating import RatingCreateAPI

urlpatterns = [
    path('', HomeAPI.as_view(), name='api_home'),  # Root URL
    path('api/auth/register/', RegisterAPI.as_view(), name='api_register'),
    path('api/auth/login/', LoginAPI.as_view(), name='api_login'),
    path('api/auth/logout/', LogoutAPI.as_view(), name='api_logout'),
    path('api/complaints/', ComplaintListCreateAPI.as_view(), name='api_complaints'),
    path('api/complaints/<int:pk>/', ComplaintDetailAPI.as_view(), name='api_complaint_detail'),
    path('api/reports/', ReportsListAPI.as_view(), name='api_reports'),
    path('api/dashboard/stats/', DashboardStatsAPI.as_view(), name='api_dashboard_stats'),
    path('api/contact/', ContactMessageAPI.as_view(), name='api_contact'),
    path('api/profile/', UserProfileAPI.as_view(), name='api_profile'),
    path('api/users/', UsersListAPI.as_view(), name='api_users'),
    path('api/email-status/', EmailStatusAPI.as_view(), name='api_email_status'),
    path('api/send-report-email/<int:complaint_id>/', SendReportEmailAPI.as_view(), name='send_report_email'),
    path('api/users/<int:user_id>/delete/', DeleteUserAPI.as_view(), name='delete_user'),
    path('api/news/', NewsListAPI.as_view(), name='api_news'),
    path('api/auth/password_change/', ChangePasswordAPI.as_view(), name='api_password_change'),
    path('api/auth/delete_account/', DeleteAccountAPI.as_view(), name='api_delete_account'),
    path('api/feedback/', RatingCreateAPI.as_view(), name='api_feedback'),
]


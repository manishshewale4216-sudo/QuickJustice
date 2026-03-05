from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Complaint, ContactMessage, Report, News, AppRating

# Custom User Admin
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'full_name', 'mobile', 'role', 'is_staff')
    list_filter = ('role',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('full_name', 'mobile')}),
        ('Permissions', {'fields': ('role',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password', 'full_name', 'mobile', 'role'),
        }),
    )
    search_fields = ('email', 'full_name', 'mobile')
    ordering = ('email',)
    filter_horizontal = ()

# Complaint Admin
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'tracking_id', 'user', 'category', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('user__email', 'category', 'description', 'tracking_id')
    readonly_fields = ('created_at',)

# Report Admin
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'complaint', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('complaint__id', 'analysis_result')
    readonly_fields = ('created_at',)

class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'source', 'published_at')
    search_fields = ('title', 'content', 'source')

@admin.register(AppRating)
class AppRatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating', 'feedback_short', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__email', 'user__full_name', 'feedback')
    readonly_fields = ('created_at',)

    def feedback_short(self, obj):
        return obj.feedback[:50] + "..." if obj.feedback and len(obj.feedback) > 50 else obj.feedback
    feedback_short.short_description = 'Feedback'

admin.site.register(User, UserAdmin)
admin.site.register(Complaint, ComplaintAdmin)
admin.site.register(ContactMessage)
admin.site.register(Report, ReportAdmin)
admin.site.register(News, NewsAdmin)

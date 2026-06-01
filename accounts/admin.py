from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    """Show profile inline within user detail"""
    model = UserProfile
    can_delete = False
    readonly_fields = ('total_tweets_analyzed', 'created_at')


# Extend default User admin
class UserAdmin(BaseUserAdmin):
    inlines = [UserProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'tweets_count', 'is_active', 'date_joined')

    def tweets_count(self, obj):
        count = getattr(obj, 'profile', None)
        if count:
            return format_html('<strong>{}</strong>', obj.profile.total_tweets_analyzed)
        return '0'
    tweets_count.short_description = 'Tweets Analyzed'


# Re-register User with custom admin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_tweets_analyzed', 'created_at']
    readonly_fields = ('user', 'total_tweets_analyzed', 'created_at')
    search_fields = ('user__username', 'user__email')


# Customize admin site header
admin.site.site_header = 'TweetAnalyzer Admin'
admin.site.site_title = 'TweetAnalyzer Admin'
admin.site.index_title = 'Dashboard'

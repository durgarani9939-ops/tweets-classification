from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """Extended user profile for additional info"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    total_tweets_analyzed = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

from django.db import models
from django.contrib.auth.models import User


class Tweet(models.Model):
    """Stores tweet text submitted by users for classification"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tweets')
    text = models.TextField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.text[:50]}..."


class Prediction(models.Model):
    """Stores ML prediction results for each tweet"""
    PREDICTION_TYPES = [
        ('spam', 'Spam Detection'),
        ('sentiment', 'Sentiment Analysis'),
    ]

    tweet = models.ForeignKey(Tweet, on_delete=models.CASCADE, related_name='predictions')
    prediction_type = models.CharField(max_length=20, choices=PREDICTION_TYPES)
    label = models.CharField(max_length=50)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.prediction_type}: {self.label} ({self.confidence}%)"

from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('classify/', views.classify_tweet_view, name='classify_tweet'),
    path('history/', views.history_view, name='history'),
    path('delete/<int:tweet_id>/', views.delete_tweet_view, name='delete_tweet'),
    path('fetch/', views.fetch_tweets_view, name='fetch_tweets'),
    path('about/', views.about_view, name='about'),
    path('charts/', views.charts_view, name='charts'),
]

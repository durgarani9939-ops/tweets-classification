import os

output = []
sep = "=" * 70

def add_section(title, code):
    output.append("")
    output.append(sep)
    output.append(f"FILE: {title}")
    output.append(sep)
    output.append("")
    output.append(code.strip())
    output.append("")

output.append(sep)
output.append("    TWEET CLASSIFICATION SYSTEM - SOURCE CODE")
output.append("    Spam Detection & Sentiment Analysis using ML")
output.append(sep)

# 1. Settings
add_section("tweetproject/settings.py (key sections)", """
from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth',
    'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles',
    'rest_framework', 'accounts', 'tweets', 'ml_engine',
]

ROOT_URLCONF = 'tweetproject.urls'
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
ML_MODELS_DIR = BASE_DIR / 'ml_engine' / 'trained_models'
""")

# 2. Project URLs
add_section("tweetproject/urls.py", """
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('tweets.urls')),
    path('', lambda request: redirect('login')),
]
""")

# 3. Accounts Models
add_section("accounts/models.py", """
from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    total_tweets_analyzed = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
""")

# 4. Accounts Forms
add_section("accounts/forms.py", """
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
""")

# 5. Accounts Views
add_section("accounts/views.py", """
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm
from .models import UserProfile

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')

@login_required
def profile_view(request):
    user = request.user
    profile = user.profile
    from tweets.models import Tweet, Prediction
    total = Tweet.objects.filter(user=user).count()
    spam = Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='spam').count()
    positive = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='positive').count()
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        profile.bio = request.POST.get('bio', '')
        profile.save()
        return redirect('profile')
    return render(request, 'accounts/profile.html', {
        'profile': profile, 'total_tweets': total, 'spam_count': spam, 'positive_count': positive,
    })

def logout_view(request):
    logout(request)
    return redirect('login')
""")

# 6. Accounts URLs
add_section("accounts/urls.py", """
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
]
""")

# 7. Tweet Models
add_section("tweets/models.py", """
from django.db import models
from django.contrib.auth.models import User

class Tweet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tweets')
    text = models.TextField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.text[:50]}..."

class Prediction(models.Model):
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
""")

# 8. Tweet Forms
add_section("tweets/forms.py", """
import re
from django import forms

class TweetForm(forms.Form):
    text = forms.CharField(
        min_length=3, max_length=280,
        widget=forms.Textarea(attrs={
            'class': 'form-control tweet-input',
            'placeholder': 'Enter a tweet to classify...', 'rows': 3,
        }),
        error_messages={
            'required': 'Please enter tweet text.',
            'max_length': 'Tweet cannot exceed 280 characters.',
        }
    )

    def clean_text(self):
        text = self.cleaned_data.get('text', '').strip()
        if not text:
            raise forms.ValidationError('Tweet text cannot be empty.')
        if re.match(r'^(.)\\1+$', text):
            raise forms.ValidationError('Tweet cannot be just repeated characters.')
        return text
""")

# 9. Tweet Views
add_section("tweets/views.py", """
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Tweet, Prediction
from .forms import TweetForm
from .twitter_service import load_tweets_from_csv
from ml_engine.classifier import get_classifier

@login_required
def dashboard_view(request):
    form = TweetForm()
    recent_tweets = Tweet.objects.filter(user=request.user).prefetch_related('predictions')[:10]
    total_tweets = Tweet.objects.filter(user=request.user).count()
    spam_count = Prediction.objects.filter(
        tweet__user=request.user, prediction_type='spam', label='spam').count()
    positive_count = Prediction.objects.filter(
        tweet__user=request.user, prediction_type='sentiment', label='positive').count()
    return render(request, 'tweets/dashboard.html', {
        'form': form, 'recent_tweets': recent_tweets,
        'total_tweets': total_tweets, 'spam_count': spam_count,
        'positive_count': positive_count,
    })

@login_required
@require_POST
def classify_tweet_view(request):
    form = TweetForm(request.POST)
    if not form.is_valid():
        return JsonResponse({'error': 'Invalid input.'}, status=400)
    text = form.cleaned_data['text']
    tweet = Tweet.objects.create(user=request.user, text=text)
    classifier = get_classifier()
    results = classifier.classify_tweet(text)
    Prediction.objects.create(tweet=tweet, prediction_type='spam',
        label=results['spam']['label'], confidence=results['spam']['confidence'])
    Prediction.objects.create(tweet=tweet, prediction_type='sentiment',
        label=results['sentiment']['label'], confidence=results['sentiment']['confidence'])
    profile = request.user.profile
    profile.total_tweets_analyzed += 1
    profile.save()
    return JsonResponse({
        'success': True, 'tweet_id': tweet.id, 'text': tweet.text,
        'spam': results['spam'], 'sentiment': results['sentiment'],
    })

@login_required
def history_view(request):
    tweets = Tweet.objects.filter(user=request.user).prefetch_related('predictions')
    return render(request, 'tweets/history.html', {'tweets': tweets})

@login_required
@require_POST
def delete_tweet_view(request, tweet_id):
    try:
        tweet = Tweet.objects.get(id=tweet_id, user=request.user)
    except Tweet.DoesNotExist:
        return JsonResponse({'error': 'Tweet not found.'}, status=404)
    tweet.delete()
    profile = request.user.profile
    if profile.total_tweets_analyzed > 0:
        profile.total_tweets_analyzed -= 1
        profile.save()
    return JsonResponse({'success': True})

@login_required
def fetch_tweets_view(request):
    query = request.GET.get('query', '')
    fetch_all = request.GET.get('fetch_all', '')
    fetched_tweets = []
    error = None
    if query or fetch_all:
        try:
            raw_tweets = load_tweets_from_csv(query=query, max_results=20)
            classifier = get_classifier()
            for t in raw_tweets:
                results = classifier.classify_tweet(t['text'])
                fetched_tweets.append({
                    'text': t['text'], 'username': t.get('username', ''),
                    'spam': results['spam'], 'sentiment': results['sentiment'],
                })
        except Exception as e:
            error = str(e)
    return render(request, 'tweets/fetch_tweets.html',
        {'query': query, 'fetched_tweets': fetched_tweets, 'error': error})

@login_required
def charts_view(request):
    user = request.user
    return render(request, 'tweets/charts.html', {
        'total_tweets': Tweet.objects.filter(user=user).count(),
        'spam_count': Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='spam').count(),
        'not_spam_count': Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='not_spam').count(),
        'positive_count': Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='positive').count(),
        'negative_count': Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='negative').count(),
        'neutral_count': Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='neutral').count(),
    })
""")

# 10. Tweet URLs
add_section("tweets/urls.py", """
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
""")

# 11. Twitter Service
add_section("tweets/twitter_service.py", """
import csv, os, random
from django.conf import settings

def load_tweets_from_csv(query='', max_results=10):
    csv_path = os.path.join(settings.BASE_DIR, 'data', 'tweets.csv')
    if not os.path.exists(csv_path):
        raise FileNotFoundError('No dataset found at data/tweets.csv.')
    tweets = []
    with open(csv_path, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = (row.get('text') or row.get('tweet') or '').strip()
            if not text:
                continue
            if query and query.lower() not in text.lower():
                continue
            tweets.append({
                'text': text,
                'created_at': row.get('date') or row.get('created_at', ''),
                'username': row.get('user') or row.get('username', 'dataset'),
            })
    if not query:
        random.shuffle(tweets)
    return tweets[:max_results]

search_tweets = load_tweets_from_csv
""")

# 12. ML Classifier (trimmed training data)
add_section("ml_engine/classifier.py", """
import os, joblib, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from django.conf import settings

class TweetClassifier:
    def __init__(self):
        self.spam_model = None
        self.sentiment_model = None
        self.models_dir = settings.ML_MODELS_DIR
        self._load_or_train_models()

    def _load_or_train_models(self):
        spam_path = os.path.join(self.models_dir, 'spam_model.pkl')
        sentiment_path = os.path.join(self.models_dir, 'sentiment_model.pkl')
        if os.path.exists(spam_path) and os.path.exists(sentiment_path):
            self.spam_model = joblib.load(spam_path)
            self.sentiment_model = joblib.load(sentiment_path)
        else:
            self._train_and_save_models()

    def _train_and_save_models(self):
        os.makedirs(self.models_dir, exist_ok=True)

        # Spam Training Data (25 spam + 25 legitimate examples)
        spam_texts = [
            "Win a FREE iPhone now! Click here immediately!",
            "Congratulations! You've won $10,000 cash prize!",
            "URGENT: Your account will be suspended. Verify now!",
            "Make $5000 per day working from home! Click link",
            "FREE gift cards! Limited time offer! Act now!",
            # ... (25 spam examples total)
            "Just had an amazing dinner with friends",
            "Working on my machine learning project for college",
            "The weather is beautiful today, perfect for a walk",
            "Learning Python programming is so much fun",
            "Preparing for my semester exams next week",
            # ... (25 not spam examples total)
        ]
        spam_labels = ['spam'] * 25 + ['not_spam'] * 25

        # Sentiment Training Data (17 positive + 17 negative + 16 neutral)
        sentiment_texts = [
            "I absolutely love this product! Best purchase ever!",
            "Had an amazing experience at the restaurant today",
            "So happy and grateful for all the support!",
            # ... (17 positive examples total)
            "This is the worst product I have ever bought",
            "Terrible customer service, will never come back",
            "Feeling really sad and disappointed today",
            # ... (17 negative examples total)
            "Going to the store to buy some groceries",
            "The meeting is scheduled for 3 PM tomorrow",
            "The temperature today is around 25 degrees",
            # ... (16 neutral examples total)
        ]
        sentiment_labels = ['positive'] * 17 + ['negative'] * 17 + ['neutral'] * 16

        # Train Spam Model (TF-IDF + Naive Bayes Pipeline)
        self.spam_model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=5000, stop_words='english', ngram_range=(1,2))),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        self.spam_model.fit(spam_texts, spam_labels)

        # Train Sentiment Model (TF-IDF + Naive Bayes Pipeline)
        self.sentiment_model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=5000, stop_words='english', ngram_range=(1,2))),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        self.sentiment_model.fit(sentiment_texts, sentiment_labels)

        # Save trained models to disk
        joblib.dump(self.spam_model, os.path.join(self.models_dir, 'spam_model.pkl'))
        joblib.dump(self.sentiment_model, os.path.join(self.models_dir, 'sentiment_model.pkl'))

    def predict_spam(self, text):
        prediction = self.spam_model.predict([text])[0]
        probabilities = self.spam_model.predict_proba([text])[0]
        confidence = round(max(probabilities) * 100, 2)
        return {'label': prediction, 'confidence': confidence,
                'label_display': 'Spam' if prediction == 'spam' else 'Not Spam'}

    def predict_sentiment(self, text):
        prediction = self.sentiment_model.predict([text])[0]
        probabilities = self.sentiment_model.predict_proba([text])[0]
        confidence = round(max(probabilities) * 100, 2)
        return {'label': prediction, 'confidence': confidence,
                'label_display': prediction.capitalize()}

    def classify_tweet(self, text):
        return {'spam': self.predict_spam(text), 'sentiment': self.predict_sentiment(text)}

# Singleton instance
_classifier = None

def get_classifier():
    global _classifier
    if _classifier is None:
        _classifier = TweetClassifier()
    return _classifier
""")

# Write to file
text = "\n".join(output)
lines = text.split("\n")
print(f"Total lines: {len(lines)}")

with open("complete_code.txt", "w", encoding="utf-8") as out:
    out.write(text)

print("File saved: complete_code.txt")

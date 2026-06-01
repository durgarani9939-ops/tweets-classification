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
            messages.success(request, 'Registration successful! Welcome to TweetAnalyzer.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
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
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


@login_required
def profile_view(request):
    """User profile page with stats and edit"""
    user = request.user
    profile = user.profile

    # Stats
    from tweets.models import Tweet, Prediction
    total_tweets = Tweet.objects.filter(user=user).count()
    spam_count = Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='spam').count()
    not_spam_count = Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='not_spam').count()
    positive_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='positive').count()
    negative_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='negative').count()
    neutral_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='neutral').count()

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        bio = request.POST.get('bio', '').strip()

        if not first_name:
            messages.error(request, 'First name is required.')
        elif not email:
            messages.error(request, 'Email is required.')
        else:
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.save()
            profile.bio = bio
            profile.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')

    context = {
        'profile': profile,
        'total_tweets': total_tweets,
        'spam_count': spam_count,
        'not_spam_count': not_spam_count,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
    }
    return render(request, 'accounts/profile.html', context)


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

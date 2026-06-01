from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Tweet, Prediction
from .forms import TweetForm
from .twitter_service import load_tweets_from_csv, search_tweets, search_tweets_api
from ml_engine.classifier import get_classifier


@login_required
def dashboard_view(request):
    """Main dashboard with tweet submission and history"""
    form = TweetForm()
    recent_tweets = Tweet.objects.filter(user=request.user).select_related().prefetch_related('predictions')[:10]

    # Stats
    total_tweets = Tweet.objects.filter(user=request.user).count()
    spam_count = Prediction.objects.filter(
        tweet__user=request.user,
        prediction_type='spam',
        label='spam'
    ).count()
    positive_count = Prediction.objects.filter(
        tweet__user=request.user,
        prediction_type='sentiment',
        label='positive'
    ).count()

    context = {
        'form': form,
        'recent_tweets': recent_tweets,
        'total_tweets': total_tweets,
        'spam_count': spam_count,
        'positive_count': positive_count,
    }
    return render(request, 'tweets/dashboard.html', context)


@login_required
@require_POST
def classify_tweet_view(request):
    """Classify a tweet and return results as JSON"""
    form = TweetForm(request.POST)
    if not form.is_valid():
        errors = []
        for field, field_errors in form.errors.items():
            for err in field_errors:
                errors.append(err)
        return JsonResponse({'error': errors[0] if errors else 'Invalid input.'}, status=400)

    text = form.cleaned_data['text']

    # Save tweet
    tweet = Tweet.objects.create(user=request.user, text=text)

    # Classify
    classifier = get_classifier()
    results = classifier.classify_tweet(text)

    # Save predictions
    spam_pred = Prediction.objects.create(
        tweet=tweet,
        prediction_type='spam',
        label=results['spam']['label'],
        confidence=results['spam']['confidence'],
    )
    sentiment_pred = Prediction.objects.create(
        tweet=tweet,
        prediction_type='sentiment',
        label=results['sentiment']['label'],
        confidence=results['sentiment']['confidence'],
    )

    # Update user profile tweet count
    profile = request.user.profile
    profile.total_tweets_analyzed += 1
    profile.save()

    return JsonResponse({
        'success': True,
        'tweet_id': tweet.id,
        'text': tweet.text,
        'spam': {
            'label': results['spam']['label'],
            'label_display': results['spam']['label_display'],
            'confidence': results['spam']['confidence'],
        },
        'sentiment': {
            'label': results['sentiment']['label'],
            'label_display': results['sentiment']['label_display'],
            'confidence': results['sentiment']['confidence'],
        },
    })


@login_required
def history_view(request):
    """View tweet classification history"""
    tweets = Tweet.objects.filter(user=request.user).prefetch_related('predictions')
    return render(request, 'tweets/history.html', {'tweets': tweets})


@login_required
@require_POST
def delete_tweet_view(request, tweet_id):
    """Delete a tweet and its predictions"""
    try:
        tweet = Tweet.objects.get(id=tweet_id, user=request.user)
    except Tweet.DoesNotExist:
        return JsonResponse({'error': 'Tweet not found.'}, status=404)

    tweet.delete()

    # Update user profile tweet count
    profile = request.user.profile
    if profile.total_tweets_analyzed > 0:
        profile.total_tweets_analyzed -= 1
        profile.save()

    return JsonResponse({'success': True})


@login_required
def fetch_tweets_view(request):
    """Fetch tweets from Twitter API or CSV dataset and classify them"""
    query = request.GET.get('query', '')
    fetch_all = request.GET.get('fetch_all', '')
    bearer_token = request.GET.get('bearer_token', '').strip()
    fetched_tweets = []
    error = None
    source = None

    if request.method == 'GET' and (query or fetch_all):
        try:
            # If user provided Bearer Token and query, use Twitter API
            if bearer_token and query:
                raw_tweets = search_tweets_api(query=query, max_results=20, bearer_token=bearer_token)
                source = 'Twitter API'
            else:
                raw_tweets = load_tweets_from_csv(query=query, max_results=20)
                source = 'CSV Dataset'

            classifier = get_classifier()
            for t in raw_tweets:
                results = classifier.classify_tweet(t['text'])
                fetched_tweets.append({
                    'text': t['text'],
                    'created_at': t.get('created_at'),
                    'username': t.get('username', ''),
                    'spam': results['spam'],
                    'sentiment': results['sentiment'],
                })
        except Exception as e:
            error = str(e)

    context = {
        'query': query,
        'bearer_token': bearer_token,
        'fetched_tweets': fetched_tweets,
        'error': error,
        'source': source,
    }
    return render(request, 'tweets/fetch_tweets.html', context)


@login_required
def about_view(request):
    """About page explaining the ML model and tech stack"""
    return render(request, 'tweets/about.html')


@login_required
def charts_view(request):
    """Charts page with analytics data"""
    user = request.user
    spam_count = Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='spam').count()
    not_spam_count = Prediction.objects.filter(tweet__user=user, prediction_type='spam', label='not_spam').count()
    positive_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='positive').count()
    negative_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='negative').count()
    neutral_count = Prediction.objects.filter(tweet__user=user, prediction_type='sentiment', label='neutral').count()
    total_tweets = Tweet.objects.filter(user=user).count()

    context = {
        'total_tweets': total_tweets,
        'spam_count': spam_count,
        'not_spam_count': not_spam_count,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
    }
    return render(request, 'tweets/charts.html', context)

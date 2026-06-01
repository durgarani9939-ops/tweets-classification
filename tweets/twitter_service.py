"""
Twitter Service - Fetches tweets from CSV dataset or Twitter API
For academic use: download tweet datasets from Kaggle and place as data/tweets.csv
"""

import csv
import os
import random
from django.conf import settings


def load_tweets_from_csv(query='', max_results=10):
    """
    Load tweets from a local CSV dataset file.
    CSV should have at least a 'text' column.
    """
    csv_path = os.path.join(settings.BASE_DIR, 'data', 'tweets.csv')

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"No dataset found at data/tweets.csv. "
            f"Download a tweet dataset from Kaggle and place it there."
        )

    tweets = []
    with open(csv_path, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Try common column names for tweet text
            text = (
                row.get('text') or
                row.get('tweet') or
                row.get('content') or
                row.get('Tweet') or
                row.get('Text') or
                ''
            ).strip()

            if not text:
                continue

            # Filter by query if provided
            if query and query.lower() not in text.lower():
                continue

            tweets.append({
                'id': row.get('id', ''),
                'text': text,
                'created_at': row.get('date') or row.get('created_at') or row.get('timestamp', ''),
                'username': row.get('user') or row.get('username') or row.get('screen_name', 'dataset'),
            })

    # Shuffle and limit results
    if query:
        result = tweets[:max_results]
    else:
        random.shuffle(tweets)
        result = tweets[:max_results]

    return result


# Keep Twitter API functions available for paid plans
def get_twitter_client():
    """Create Tweepy client (requires paid Twitter API plan)"""
    try:
        import tweepy
    except ImportError:
        raise ImportError("Install tweepy: pip install tweepy")

    bearer = settings.TWITTER_BEARER_TOKEN or None
    return tweepy.Client(
        bearer_token=bearer,
        consumer_key=settings.TWITTER_API_KEY,
        consumer_secret=settings.TWITTER_API_SECRET,
        access_token=settings.TWITTER_ACCESS_TOKEN,
        access_token_secret=settings.TWITTER_ACCESS_SECRET,
    )


# Alias so any import of search_tweets works
search_tweets = load_tweets_from_csv


def search_tweets_api(query, max_results=10, bearer_token=None):
    """Search tweets via Twitter API using user-provided Bearer Token"""
    try:
        import tweepy
    except ImportError:
        raise ImportError("Install tweepy: pip install tweepy")

    if not bearer_token:
        raise ValueError("Please enter your Twitter API Bearer Token.")

    client = tweepy.Client(bearer_token=bearer_token)
    response = client.search_recent_tweets(
        query=query,
        max_results=max(10, min(max_results, 100)),
        tweet_fields=['created_at', 'author_id', 'lang'],
    )

    tweets = []
    if response.data:
        for tweet in response.data:
            tweets.append({
                'id': tweet.id,
                'text': tweet.text,
                'created_at': str(tweet.created_at) if tweet.created_at else '',
                'username': str(tweet.author_id) if tweet.author_id else 'twitter_user',
            })
    return tweets

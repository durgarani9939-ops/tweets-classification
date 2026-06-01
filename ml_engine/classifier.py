"""
Tweet Classification Engine
Uses Naive Bayes for Spam Detection and Sentiment Analysis
"""

import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from django.conf import settings


class TweetClassifier:
    """Handles spam detection and sentiment analysis for tweets"""

    def __init__(self):
        self.spam_model = None
        self.sentiment_model = None
        self.models_dir = settings.ML_MODELS_DIR
        self._load_or_train_models()

    def _load_or_train_models(self):
        """Load existing models or train new ones"""
        spam_path = os.path.join(self.models_dir, 'spam_model.pkl')
        sentiment_path = os.path.join(self.models_dir, 'sentiment_model.pkl')

        if os.path.exists(spam_path) and os.path.exists(sentiment_path):
            self.spam_model = joblib.load(spam_path)
            self.sentiment_model = joblib.load(sentiment_path)
        else:
            self._train_and_save_models()

    def _train_and_save_models(self):
        """Train models on sample data and save them"""
        os.makedirs(self.models_dir, exist_ok=True)

        # --- Spam Detection Training Data ---
        spam_texts = [
            # Spam examples
            "Win a FREE iPhone now! Click here immediately!",
            "Congratulations! You've won $10,000 cash prize!",
            "URGENT: Your account will be suspended. Verify now!",
            "Make $5000 per day working from home! Click link",
            "FREE gift cards! Limited time offer! Act now!",
            "You have been selected as a winner! Claim your prize",
            "Buy cheap followers and likes instantly!",
            "Hot singles in your area want to meet you!",
            "Lose 30 pounds in 30 days! Miracle pill!",
            "Get rich quick! Secret investment opportunity!",
            "CLICK HERE for free money! No scam!",
            "Your account has been compromised! Reset password at this link",
            "Earn money fast! Work from home opportunity!",
            "Free trial! No credit card needed! Sign up now!",
            "You won a lottery! Send your bank details to claim",
            "Buy followers cheap! Grow your account fast!",
            "Amazing deal! 90% off designer items! Limited stock!",
            "Double your bitcoin investment in 24 hours!",
            "Free Netflix premium account! DM for details",
            "Congratulations you are our lucky winner today!",
            "Make money online with this one simple trick",
            "Your package is waiting! Click to confirm delivery",
            "Get 10000 followers free! No survey required",
            "Investment opportunity! Guaranteed 500% returns!",
            "Free iPhone 15 giveaway! Retweet to enter!",
            # Not spam examples
            "Just had an amazing dinner with friends at the new restaurant",
            "Working on my machine learning project for college",
            "The weather is beautiful today, perfect for a walk",
            "Just finished reading a great book about history",
            "Excited about the new movie releasing this weekend",
            "Had a productive day at work today",
            "Learning Python programming is so much fun",
            "My team won the cricket match yesterday!",
            "Cooking pasta for dinner tonight, any recipe suggestions?",
            "Just completed my morning workout routine",
            "The sunset looks absolutely stunning from my balcony",
            "Started a new online course on data science",
            "Traffic was terrible today, took 2 hours to reach office",
            "Happy birthday to my best friend! Have a great day!",
            "Just adopted a cute little puppy from the shelter",
            "Attended a really informative tech meetup today",
            "Finally submitted my assignment before the deadline",
            "The concert last night was absolutely incredible",
            "Trying out a new coffee shop in the neighborhood",
            "Just watched an amazing documentary about space exploration",
            "Preparing for my semester exams next week",
            "Had a great conversation with my professor about AI",
            "The food at the college canteen was actually good today",
            "Went for a long drive with family this weekend",
            "Just finished setting up my new development environment",
        ]
        spam_labels = ['spam'] * 25 + ['not_spam'] * 25

        # --- Sentiment Analysis Training Data ---
        sentiment_texts = [
            # Positive
            "I absolutely love this product! Best purchase ever!",
            "Had an amazing experience at the restaurant today",
            "So happy and grateful for all the support!",
            "This is the best day of my life!",
            "Wonderful performance by the team, truly inspiring!",
            "I'm so excited about this new opportunity!",
            "The service was excellent and staff was very friendly",
            "Feeling blessed and thankful for everything",
            "Great movie! Highly recommend to everyone!",
            "The weather is perfect and I'm feeling fantastic",
            "Just got promoted at work! Dreams do come true!",
            "This book changed my perspective on life, loved it!",
            "Amazing concert! The energy was incredible!",
            "So proud of my achievements this semester!",
            "Beautiful sunset, feeling peaceful and content",
            "Finally reached my fitness goal! Hard work pays off!",
            "The trip was absolutely wonderful and memorable",
            # Negative
            "This is the worst product I have ever bought",
            "Terrible customer service, will never come back",
            "I'm so frustrated with this broken software",
            "The movie was awful and a complete waste of time",
            "Feeling really sad and disappointed today",
            "Worst experience ever at this restaurant",
            "I hate how slow this website loads every time",
            "Very unhappy with the quality of this product",
            "The service was horrible and rude staff",
            "So angry about the unfair treatment at work",
            "This app keeps crashing, totally useless!",
            "Disappointed with the exam results, feeling down",
            "The food was tasteless and overpriced",
            "Terrible weather ruined our entire trip",
            "I regret buying this, complete waste of money",
            "Feeling stressed and overwhelmed with deadlines",
            "The hotel room was dirty and uncomfortable",
            # Neutral
            "Going to the store to buy some groceries",
            "The meeting is scheduled for 3 PM tomorrow",
            "Just read an article about climate change",
            "The temperature today is around 25 degrees",
            "I have a class at 10 AM in the morning",
            "The report needs to be submitted by Friday",
            "Walking to the bus stop to catch the 5 o'clock bus",
            "The library opens at 9 AM on weekdays",
            "Attended the weekly team standup meeting",
            "The new policy will be effective from next month",
            "Checked the news headlines this morning",
            "The train was on time today as expected",
            "Having lunch at the usual place in the cafeteria",
            "The assignment requires a 2000 word essay",
            "Updated my resume with recent work experience",
            "The semester starts on January 15th this year",
        ]
        sentiment_labels = ['positive'] * 17 + ['negative'] * 17 + ['neutral'] * 16

        # Train Spam Detection Model
        self.spam_model = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2),
                lowercase=True
            )),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        self.spam_model.fit(spam_texts, spam_labels)

        # Train Sentiment Analysis Model
        self.sentiment_model = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2),
                lowercase=True
            )),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        self.sentiment_model.fit(sentiment_texts, sentiment_labels)

        # Save trained models
        joblib.dump(self.spam_model, os.path.join(self.models_dir, 'spam_model.pkl'))
        joblib.dump(self.sentiment_model, os.path.join(self.models_dir, 'sentiment_model.pkl'))

    def predict_spam(self, text):
        """Predict if a tweet is spam or not"""
        prediction = self.spam_model.predict([text])[0]
        probabilities = self.spam_model.predict_proba([text])[0]
        confidence = round(max(probabilities) * 100, 2)
        return {
            'label': prediction,
            'confidence': confidence,
            'label_display': 'Spam' if prediction == 'spam' else 'Not Spam'
        }

    def predict_sentiment(self, text):
        """Predict sentiment of a tweet"""
        prediction = self.sentiment_model.predict([text])[0]
        probabilities = self.sentiment_model.predict_proba([text])[0]
        confidence = round(max(probabilities) * 100, 2)
        return {
            'label': prediction,
            'confidence': confidence,
            'label_display': prediction.capitalize()
        }

    def classify_tweet(self, text):
        """Run both spam detection and sentiment analysis"""
        return {
            'spam': self.predict_spam(text),
            'sentiment': self.predict_sentiment(text),
        }


# Singleton instance
_classifier = None


def get_classifier():
    """Get or create the classifier singleton"""
    global _classifier
    if _classifier is None:
        _classifier = TweetClassifier()
    return _classifier

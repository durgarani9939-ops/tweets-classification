import re
from django import forms


class TweetForm(forms.Form):
    """Form for submitting a tweet for classification"""
    text = forms.CharField(
        min_length=3,
        max_length=280,
        widget=forms.Textarea(attrs={
            'class': 'form-control tweet-input',
            'placeholder': 'Enter a tweet to classify...',
            'rows': 3,
            'id': 'tweet-text',
        }),
        label='Tweet Text',
        error_messages={
            'required': 'Please enter tweet text.',
            'min_length': 'Tweet must be at least 3 characters long.',
            'max_length': 'Tweet cannot exceed 280 characters.',
        }
    )

    def clean_text(self):
        text = self.cleaned_data.get('text', '').strip()
        if not text:
            raise forms.ValidationError('Tweet text cannot be empty or just spaces.')
        if len(text) < 3:
            raise forms.ValidationError('Tweet must be at least 3 characters long.')
        if re.match(r'^(.)\1+$', text):
            raise forms.ValidationError('Tweet cannot be just repeated characters.')
        return text

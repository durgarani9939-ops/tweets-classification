from django.contrib import admin
from django.utils.html import format_html
from .models import Tweet, Prediction


class PredictionInline(admin.TabularInline):
    """Show predictions inline within tweet detail"""
    model = Prediction
    extra = 0
    readonly_fields = ('prediction_type', 'label', 'confidence_bar', 'created_at')
    fields = ('prediction_type', 'label', 'confidence_bar', 'created_at')

    def confidence_bar(self, obj):
        color = '#27ae60' if obj.confidence >= 70 else '#f39c12' if obj.confidence >= 50 else '#e74c3c'
        return format_html(
            '<div style="width:100px;background:#eee;border-radius:4px;overflow:hidden;">'
            '<div style="width:{}%;background:{};height:18px;border-radius:4px;text-align:center;'
            'color:white;font-size:11px;font-weight:bold;line-height:18px;">{:.1f}%</div></div>',
            obj.confidence, color, obj.confidence
        )
    confidence_bar.short_description = 'Confidence'

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Tweet)
class TweetAdmin(admin.ModelAdmin):
    list_display = ('short_text', 'user_link', 'spam_status', 'sentiment_status', 'created_at')
    list_filter = ('created_at', 'user', 'predictions__prediction_type', 'predictions__label')
    search_fields = ('text', 'user__username', 'user__email')
    ordering = ('-created_at',)
    readonly_fields = ('user', 'text', 'created_at')
    date_hierarchy = 'created_at'
    list_per_page = 25
    inlines = [PredictionInline]
    actions = ['delete_selected_tweets']

    def short_text(self, obj):
        text = obj.text[:80] + '...' if len(obj.text) > 80 else obj.text
        return format_html('<span title="{}">{}</span>', obj.text, text)
    short_text.short_description = 'Tweet Text'

    def user_link(self, obj):
        return format_html('<strong>{}</strong>', obj.user.username)
    user_link.short_description = 'User'

    def spam_status(self, obj):
        pred = obj.predictions.filter(prediction_type='spam').first()
        if not pred:
            return '-'
        if pred.label == 'spam':
            return format_html('<span style="color:#e74c3c;font-weight:bold;">Spam ({:.0f}%)</span>', pred.confidence)
        return format_html('<span style="color:#27ae60;font-weight:bold;">Clean ({:.0f}%)</span>', pred.confidence)
    spam_status.short_description = 'Spam'

    def sentiment_status(self, obj):
        pred = obj.predictions.filter(prediction_type='sentiment').first()
        if not pred:
            return '-'
        colors = {'positive': '#27ae60', 'negative': '#e74c3c', 'neutral': '#f39c12'}
        color = colors.get(pred.label, '#888')
        return format_html('<span style="color:{};font-weight:bold;">{} ({:.0f}%)</span>', color, pred.label.title(), pred.confidence)
    sentiment_status.short_description = 'Sentiment'

    def delete_selected_tweets(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} tweet(s) deleted successfully.')
    delete_selected_tweets.short_description = 'Delete selected tweets'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user').prefetch_related('predictions')


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('tweet_short', 'prediction_type', 'label_colored', 'confidence_bar', 'tweet_user', 'created_at')
    list_filter = ('prediction_type', 'label', 'created_at')
    search_fields = ('tweet__text', 'tweet__user__username')
    ordering = ('-created_at',)
    readonly_fields = ('tweet', 'prediction_type', 'label', 'confidence', 'created_at')
    list_per_page = 25

    def tweet_short(self, obj):
        text = obj.tweet.text[:60] + '...' if len(obj.tweet.text) > 60 else obj.tweet.text
        return text
    tweet_short.short_description = 'Tweet'

    def tweet_user(self, obj):
        return obj.tweet.user.username
    tweet_user.short_description = 'User'

    def label_colored(self, obj):
        colors = {
            'spam': '#e74c3c', 'not_spam': '#27ae60',
            'positive': '#27ae60', 'negative': '#e74c3c', 'neutral': '#f39c12',
        }
        color = colors.get(obj.label, '#888')
        return format_html('<span style="background:{};color:white;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:bold;">{}</span>', color, obj.label.replace('_', ' ').title())
    label_colored.short_description = 'Label'

    def confidence_bar(self, obj):
        color = '#27ae60' if obj.confidence >= 70 else '#f39c12' if obj.confidence >= 50 else '#e74c3c'
        return format_html(
            '<div style="width:100px;background:#eee;border-radius:4px;overflow:hidden;">'
            '<div style="width:{}%;background:{};height:18px;border-radius:4px;text-align:center;'
            'color:white;font-size:11px;font-weight:bold;line-height:18px;">{:.1f}%</div></div>',
            obj.confidence, color, obj.confidence
        )
    confidence_bar.short_description = 'Confidence'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('tweet', 'tweet__user')

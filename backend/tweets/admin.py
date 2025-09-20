from django.contrib import admin
from .models import Tweet, ModelPerformance, UserFeedback

@admin.register(Tweet)
class TweetAdmin(admin.ModelAdmin):
    list_display = ['id', 'text_preview', 'predicted_target', 'confidence_score', 'created_at']
    list_filter = ['predicted_target', 'keyword', 'created_at']
    search_fields = ['text', 'keyword', 'location']
    readonly_fields = ['created_at', 'updated_at']
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Text Preview'

@admin.register(ModelPerformance)
class ModelPerformanceAdmin(admin.ModelAdmin):
    list_display = ['model_version', 'accuracy', 'f1_score', 'training_date']
    list_filter = ['training_date', 'model_version']
    readonly_fields = ['training_date']

@admin.register(UserFeedback)
class UserFeedbackAdmin(admin.ModelAdmin):
    list_display = ['tweet', 'user_correction', 'created_at']
    list_filter = ['user_correction', 'created_at']
    readonly_fields = ['created_at']
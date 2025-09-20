from rest_framework import serializers
from .models import Tweet, ModelPerformance, UserFeedback

class TweetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tweet
        fields = '__all__'
        read_only_fields = ('predicted_target', 'confidence_score', 'created_at', 'updated_at')

class TweetPredictionSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=280)
    keyword = serializers.CharField(max_length=100, required=False, allow_blank=True)
    location = serializers.CharField(max_length=255, required=False, allow_blank=True)

class ModelPerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelPerformance
        fields = '__all__'

class UserFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserFeedback
        fields = '__all__'

class BulkTweetSerializer(serializers.Serializer):
    tweets = serializers.ListField(
        child=serializers.CharField(max_length=280),
        min_length=1,
        max_length=100
    )
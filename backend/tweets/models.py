from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Tweet(models.Model):
    tweet_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    text = models.TextField()
    location = models.CharField(max_length=255, null=True, blank=True)
    keyword = models.CharField(max_length=100, null=True, blank=True)
    target = models.IntegerField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )  # Actual label if available
    predicted_target = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )  # Model prediction
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Tweet {self.id}: {'Disaster' if self.predicted_target else 'Not Disaster'}"

class ModelPerformance(models.Model):
    model_version = models.CharField(max_length=50)
    accuracy = models.FloatField()
    precision_score = models.FloatField()
    recall_score = models.FloatField()
    f1_score = models.FloatField()
    training_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-training_date']

class UserFeedback(models.Model):
    tweet = models.ForeignKey(Tweet, on_delete=models.CASCADE)
    user_correction = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    feedback_text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
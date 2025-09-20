from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
import pandas as pd

from .models import Tweet, ModelPerformance, UserFeedback
from .serializers import (
    TweetSerializer, TweetPredictionSerializer, 
    ModelPerformanceSerializer, UserFeedbackSerializer,
    BulkTweetSerializer
)
from .ml_service import ml_service

class TweetViewSet(viewsets.ModelViewSet):
    queryset = Tweet.objects.all()
    serializer_class = TweetSerializer
    
    def get_queryset(self):
        queryset = Tweet.objects.all()
        
        # Filter by disaster status
        is_disaster = self.request.query_params.get('is_disaster')
        if is_disaster is not None:
            queryset = queryset.filter(predicted_target=1 if is_disaster.lower() == 'true' else 0)
        
        # Filter by keyword
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(keyword__icontains=keyword)
        
        # Filter by location
        location = self.request.query_params.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        # Filter by confidence threshold
        min_confidence = self.request.query_params.get('min_confidence')
        if min_confidence:
            try:
                min_conf = float(min_confidence)
                queryset = queryset.filter(confidence_score__gte=min_conf)
            except ValueError:
                pass
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def predict_single(self, request):
        """Predict a single tweet"""
        serializer = TweetPredictionSerializer(data=request.data)
        if serializer.is_valid():
            text = serializer.validated_data['text']
            keyword = serializer.validated_data.get('keyword', '')
            location = serializer.validated_data.get('location', '')
            
            # Get prediction
            result = ml_service.predict_tweet(text, keyword)
            
            # Save to database
            tweet = Tweet.objects.create(
                text=text,
                keyword=keyword,
                location=location,
                predicted_target=result['prediction'],
                confidence_score=result['confidence']
            )
            
            return Response({
                'tweet_id': tweet.id,
                'prediction': result['prediction'],
                'confidence': result['confidence'],
                'is_disaster': result['is_disaster'],
                'message': 'Disaster tweet detected!' if result['is_disaster'] else 'Non-disaster tweet'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def predict_bulk(self, request):
        """Predict multiple tweets at once"""
        serializer = BulkTweetSerializer(data=request.data)
        if serializer.is_valid():
            tweets_text = serializer.validated_data['tweets']
            
            # Prepare data for prediction
            tweets_data = [{'text': text, 'keyword': ''} for text in tweets_text]
            
            # Get predictions
            results = ml_service.predict_bulk_tweets(tweets_data)
            
            # Save to database
            tweet_objects = []
            for result in results:
                tweet_objects.append(Tweet(
                    text=result['text'],
                    keyword=result['keyword'],
                    predicted_target=result['prediction'],
                    confidence_score=result['confidence']
                ))
            
            Tweet.objects.bulk_create(tweet_objects)
            
            # Summary statistics
            disaster_count = sum(1 for r in results if r['is_disaster'])
            total_count = len(results)
            
            return Response({
                'total_tweets': total_count,
                'disaster_tweets': disaster_count,
                'non_disaster_tweets': total_count - disaster_count,
                'results': results
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def analytics(self, request):
        """Get analytics data"""
        # Time-based analysis
        last_24h = timezone.now() - timedelta(hours=24)
        last_7d = timezone.now() - timedelta(days=7)
        
        total_tweets = Tweet.objects.count()
        disaster_tweets = Tweet.objects.filter(predicted_target=1).count()
        recent_tweets_24h = Tweet.objects.filter(created_at__gte=last_24h).count()
        recent_disasters_24h = Tweet.objects.filter(
            created_at__gte=last_24h, 
            predicted_target=1
        ).count()
        
        # Top keywords in disaster tweets
        top_keywords = Tweet.objects.filter(
            predicted_target=1,
            keyword__isnull=False
        ).exclude(keyword='').values('keyword').annotate(
            count=Count('keyword')
        ).order_by('-count')[:10]
        
        # Confidence distribution
        high_confidence = Tweet.objects.filter(confidence_score__gte=0.8).count()
        medium_confidence = Tweet.objects.filter(
            confidence_score__gte=0.6, 
            confidence_score__lt=0.8
        ).count()
        low_confidence = Tweet.objects.filter(confidence_score__lt=0.6).count()
        
        return Response({
            'total_tweets': total_tweets,
            'disaster_tweets': disaster_tweets,
            'non_disaster_tweets': total_tweets - disaster_tweets,
            'recent_24h': {
                'total': recent_tweets_24h,
                'disasters': recent_disasters_24h
            },
            'top_keywords': list(top_keywords),
            'confidence_distribution': {
                'high': high_confidence,
                'medium': medium_confidence,
                'low': low_confidence
            }
        })

class ModelPerformanceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ModelPerformance.objects.all()
    serializer_class = ModelPerformanceSerializer

class UserFeedbackViewSet(viewsets.ModelViewSet):
    queryset = UserFeedback.objects.all()
    serializer_class = UserFeedbackSerializer
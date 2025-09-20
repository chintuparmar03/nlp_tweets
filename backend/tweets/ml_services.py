import os
import joblib
from django.conf import settings
from .models import Tweet
import logging

logger = logging.getLogger(__name__)

class MLService:
    _instance = None
    _model = None
    _preprocessor = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.load_model()
        return cls._instance
    
    def load_model(self):
        """Load the trained ML model"""
        try:
            # Import here to avoid circular imports
            from model_trainer import DisasterTweetClassifier
            
            self._classifier = DisasterTweetClassifier()
            
            if os.path.exists(settings.ML_MODEL_PATH) and os.path.exists(settings.ML_VECTORIZER_PATH):
                self._classifier.load_model(settings.ML_MODEL_PATH, settings.ML_VECTORIZER_PATH)
                logger.info("ML model loaded successfully")
            else:
                logger.warning("ML model files not found. Please train the model first.")
                self._classifier = None
                
        except Exception as e:
            logger.error(f"Error loading ML model: {e}")
            self._classifier = None
    
    def predict_tweet(self, text, keyword=''):
        """Predict if a tweet is disaster-related"""
        if self._classifier is None:
            return {
                'prediction': 0,
                'confidence': 0.5,
                'is_disaster': False,
                'error': 'Model not loaded'
            }
        
        try:
            result = self._classifier.predict_tweet(text, keyword)
            return result
        except Exception as e:
            logger.error(f"Error predicting tweet: {e}")
            return {
                'prediction': 0,
                'confidence': 0.5,
                'is_disaster': False,
                'error': str(e)
            }
    
    def predict_bulk_tweets(self, tweets_data):
        """Predict multiple tweets at once"""
        results = []
        for tweet_data in tweets_data:
            text = tweet_data.get('text', '')
            keyword = tweet_data.get('keyword', '')
            result = self.predict_tweet(text, keyword)
            results.append({
                'text': text,
                'keyword': keyword,
                **result
            })
        return results

# Singleton instance
ml_service = MLService()
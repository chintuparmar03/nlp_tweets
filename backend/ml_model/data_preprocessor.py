import pandas as pd
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
import joblib

# Download NLTK data
nltk.download('punkt')
nltk.download('stopwords')

class DisasterTweetPreprocessor:
    def __init__(self):
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(
            max_features=10000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
    def clean_text(self, text):
        """Clean and preprocess tweet text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove user mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def preprocess_tweet(self, text):
        """Full preprocessing pipeline for a single tweet"""
        # Clean text
        cleaned_text = self.clean_text(text)
        
        # Tokenize
        tokens = word_tokenize(cleaned_text)
        
        # Remove stopwords and stem
        processed_tokens = [
            self.stemmer.stem(token) 
            for token in tokens 
            if token not in self.stop_words and len(token) > 2
        ]
        
        return ' '.join(processed_tokens)
    
    def fit_vectorizer(self, texts):
        """Fit the TF-IDF vectorizer on training data"""
        processed_texts = [self.preprocess_tweet(text) for text in texts]
        self.vectorizer.fit(processed_texts)
        return self.vectorizer
    
    def transform_texts(self, texts):
        """Transform texts to TF-IDF vectors"""
        processed_texts = [self.preprocess_tweet(text) for text in texts]
        return self.vectorizer.transform(processed_texts)
    
    def save_vectorizer(self, filepath):
        """Save the fitted vectorizer"""
        joblib.dump(self.vectorizer, filepath)
    
    def load_vectorizer(self, filepath):
        """Load a saved vectorizer"""
        self.vectorizer = joblib.load(filepath)
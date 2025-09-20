import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import joblib
from data_preprocessor import DisasterTweetPreprocessor

class DisasterTweetClassifier:
    def __init__(self):
        self.preprocessor = DisasterTweetPreprocessor()
        self.models = {
            'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'logistic_regression': LogisticRegression(random_state=42),
            'naive_bayes': MultinomialNB(),
            'svm': SVC(probability=True, random_state=42)
        }
        self.best_model = None
        self.best_model_name = None
        
    def load_data(self, filepath):
        """Load the Kaggle disaster tweets dataset"""
        df = pd.read_csv(filepath)
        return df
    
    def prepare_data(self, df):
        """Prepare data for training"""
        # Handle missing values
        df['text'] = df['text'].fillna('')
        df['keyword'] = df['keyword'].fillna('')
        df['location'] = df['location'].fillna('')
        
        # Combine text with keyword for better context
        df['combined_text'] = df['text'] + ' ' + df['keyword']
        
        return df
    
    def train_models(self, df):
        """Train multiple models and select the best one"""
        # Prepare data
        df = self.prepare_data(df)
        
        # Fit vectorizer and transform texts
        X_text = self.preprocessor.fit_vectorizer(df['combined_text'])
        X = self.preprocessor.transform_texts(df['combined_text'])
        y = df['target']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        best_score = 0
        model_scores = {}
        
        # Train and evaluate each model
        for name, model in self.models.items():
            print(f"Training {name}...")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='f1')
            avg_cv_score = cv_scores.mean()
            
            # Test set evaluation
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred)
            recall = recall_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred)
            
            model_scores[name] = {
                'cv_score': avg_cv_score,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1
            }
            
            print(f"{name} - F1: {f1:.4f}, Accuracy: {accuracy:.4f}")
            
            # Select best model based on F1 score
            if f1 > best_score:
                best_score = f1
                self.best_model = model
                self.best_model_name = name
        
        print(f"\nBest model: {self.best_model_name} with F1 score: {best_score:.4f}")
        return model_scores
    
    def predict_tweet(self, text, keyword=''):
        """Predict if a single tweet is disaster-related"""
        if self.best_model is None:
            raise ValueError("Model not trained yet!")
        
        combined_text = text + ' ' + keyword
        X = self.preprocessor.transform_texts([combined_text])
        
        prediction = self.best_model.predict(X)[0]
        confidence = self.best_model.predict_proba(X)[0].max()
        
        return {
            'prediction': int(prediction),
            'confidence': float(confidence),
            'is_disaster': bool(prediction)
        }
    
    def save_model(self, model_path, vectorizer_path):
        """Save the trained model and vectorizer"""
        joblib.dump(self.best_model, model_path)
        self.preprocessor.save_vectorizer(vectorizer_path)
        
        # Save model metadata
        metadata = {
            'model_name': self.best_model_name,
            'model_type': type(self.best_model).__name__
        }
        joblib.dump(metadata, model_path.replace('.pkl', '_metadata.pkl'))
    
    def load_model(self, model_path, vectorizer_path):
        """Load a saved model and vectorizer"""
        self.best_model = joblib.load(model_path)
        self.preprocessor.load_vectorizer(vectorizer_path)
        
        # Load metadata
        metadata = joblib.load(model_path.replace('.pkl', '_metadata.pkl'))
        self.best_model_name = metadata['model_name']

# Training script
if __name__ == "__main__":
    classifier = DisasterTweetClassifier()
    
    # Load data (download from Kaggle first)
    df = classifier.load_data('train.csv')
    
    # Train models
    scores = classifier.train_models(df)
    
    # Save the best model
    classifier.save_model('disaster_model.pkl', 'disaster_vectorizer.pkl')
    
    print("Model training completed and saved!")
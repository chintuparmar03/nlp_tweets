from django.core.management.base import BaseCommand
from django.conf import settings
import os
import pandas as pd
from tweets.models import ModelPerformance
import sys
sys.path.append(os.path.join(settings.BASE_DIR, 'ml_models'))
from model_trainer import DisasterTweetClassifier

class Command(BaseCommand):
    help = 'Train the disaster tweet classification model'

    def add_arguments(self, parser):
        parser.add_argument(
            '--data-file',
            type=str,
            help='Path to the training CSV file',
            required=True
        )
        parser.add_argument(
            '--model-version',
            type=str,
            default='v1.0',
            help='Version name for this model'
        )

    def handle(self, *args, **options):
        data_file = options['data_file']
        model_version = options['model_version']
        
        if not os.path.exists(data_file):
            self.stdout.write(
                self.style.ERROR(f'Data file not found: {data_file}')
            )
            return
        
        self.stdout.write('Starting model training...')
        
        # Initialize classifier
        classifier = DisasterTweetClassifier()
        
        # Load and train
        df = classifier.load_data(data_file)
        scores = classifier.train_models(df)
        
        # Save model
        os.makedirs(os.path.dirname(settings.ML_MODEL_PATH), exist_ok=True)
        classifier.save_model(settings.ML_MODEL_PATH, settings.ML_VECTORIZER_PATH)
        
        # Save performance metrics
        best_model_scores = scores[classifier.best_model_name]
        ModelPerformance.objects.create(
            model_version=model_version,
            accuracy=best_model_scores['accuracy'],
            precision_score=best_model_scores['precision'],
            recall_score=best_model_scores['recall'],
            f1_score=best_model_scores['f1']
        )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Model training completed! Best model: {classifier.best_model_name} '
                f'with F1 score: {best_model_scores["f1"]:.4f}'
            )
        )
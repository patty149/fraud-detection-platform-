#!/usr/bin/env python3
"""Ensemble model combining Isolation Forest and XGBoost for robust fraud detection."""

import pandas as pd
import numpy as np
from isolation_forest import IsolationForestDetector
from xgboost_classifier import XGBoostFraudDetector
import os

class EnsembleFraudDetector:
    def __init__(self, isolation_weight=0.3, xgboost_weight=0.7):
        """
        Initialize ensemble fraud detector.
        
        Args:
            isolation_weight: Weight for isolation forest predictions
            xgboost_weight: Weight for XGBoost predictions
        """
        self.isolation_detector = IsolationForestDetector()
        self.xgboost_detector = XGBoostFraudDetector()
        self.isolation_weight = isolation_weight
        self.xgboost_weight = xgboost_weight
        self.is_trained = False
        
    def train(self, df):
        """Train both models."""
        print("🤖 Training Ensemble Fraud Detection System...")
        print("=" * 50)
        
        # Train isolation forest (unsupervised)
        isolation_metrics = self.isolation_detector.train(df)
        print()
        
        # Train XGBoost (supervised)
        xgboost_metrics = self.xgboost_detector.train(df)
        print()
        
        self.is_trained = True
        
        # Combined metrics
        ensemble_metrics = {
            'isolation_forest': isolation_metrics,
            'xgboost': xgboost_metrics,
            'ensemble_weights': {
                'isolation': self.isolation_weight,
                'xgboost': self.xgboost_weight
            }
        }
        
        print("�� Ensemble model training completed!")
        print(f"   - Isolation Forest weight: {self.isolation_weight}")
        print(f"   - XGBoost weight: {self.xgboost_weight}")
        
        return ensemble_metrics
    
    def predict(self, df):
        """Make ensemble predictions."""
        if not self.is_trained:
            raise ValueError("Ensemble model must be trained before prediction")
        
        # Get predictions from both models
        isolation_results = self.isolation_detector.predict(df)
        xgboost_results = self.xgboost_detector.predict(df)
        
        # Combine predictions using weighted average
        ensemble_score = (
            isolation_results['fraud_score'] * self.isolation_weight +
            xgboost_results['fraud_probability'] * self.xgboost_weight
        )
        
        # Determine final fraud prediction (threshold at 0.5)
        ensemble_prediction = (ensemble_score > 0.5).astype(int)
        
        # Create risk categories
        risk_category = pd.cut(ensemble_score, 
                             bins=[0, 0.3, 0.7, 1.0], 
                             labels=['low', 'medium', 'high'])
        
        results = pd.DataFrame({
            'fraud_score': ensemble_score * 100,  # 0-100 scale
            'fraud_prediction': ensemble_prediction,
            'risk_category': risk_category,
            'isolation_score': isolation_results['fraud_score'],
            'xgboost_score': xgboost_results['fraud_probability'],
            'confidence': np.abs(ensemble_score - 0.5) * 2  # Confidence in prediction
        })
        
        return results
    
    def analyze_transaction(self, transaction_data):
        """Analyze a single transaction and return detailed results."""
        if isinstance(transaction_data, dict):
            df = pd.DataFrame([transaction_data])
        else:
            df = pd.DataFrame([transaction_data.to_dict()])
        
        results = self.predict(df)
        
        analysis = {
            'fraud_score': float(results['fraud_score'].iloc[0]),
            'risk_category': str(results['risk_category'].iloc[0]),
            'fraud_prediction': bool(results['fraud_prediction'].iloc[0]),
            'confidence': float(results['confidence'].iloc[0]),
            'recommendation': self._get_recommendation(results.iloc[0])
        }
        
        return analysis
    
    def _get_recommendation(self, result):
        """Get recommendation based on fraud score."""
        score = result['fraud_score']
        
        if score >= 70:
            return "🚨 HIGH RISK: Block transaction and require manual review"
        elif score >= 40:
            return "⚠️ MEDIUM RISK: Flag for additional verification"
        else:
            return "✅ LOW RISK: Approve transaction"
    
    def get_model_performance(self, test_df):
        """Get performance metrics for the ensemble model."""
        if 'is_fraud' not in test_df.columns:
            return {"error": "Test data must contain 'is_fraud' column for performance evaluation"}
        
        # Make predictions
        results = self.predict(test_df)
        
        # Calculate metrics
        y_true = test_df['is_fraud']
        y_pred = results['fraud_prediction']
        y_score = results['fraud_score'] / 100
        
        # Confusion matrix
        tp = ((y_true == 1) & (y_pred == 1)).sum()
        tn = ((y_true == 0) & (y_pred == 0)).sum()
        fp = ((y_true == 0) & (y_pred == 1)).sum()
        fn = ((y_true == 1) & (y_pred == 0)).sum()
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        accuracy = (tp + tn) / len(y_true)
        
        performance = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1_score),
            'true_positives': int(tp),
            'true_negatives': int(tn),
            'false_positives': int(fp),
            'false_negatives': int(fn)
        }
        
        return performance
    
    def save_models(self, base_path):
        """Save both models."""
        os.makedirs(base_path, exist_ok=True)
        
        isolation_path = os.path.join(base_path, 'isolation_forest.pkl')
        xgboost_path = os.path.join(base_path, 'xgboost_classifier.pkl')
        
        self.isolation_detector.save_model(isolation_path)
        self.xgboost_detector.save_model(xgboost_path)
        
        print(f"✅ Ensemble models saved to {base_path}")
    
    def load_models(self, base_path):
        """Load both models."""
        isolation_path = os.path.join(base_path, 'isolation_forest.pkl')
        xgboost_path = os.path.join(base_path, 'xgboost_classifier.pkl')
        
        self.isolation_detector.load_model(isolation_path)
        self.xgboost_detector.load_model(xgboost_path)
        self.is_trained = True
        
        print(f"✅ Ensemble models loaded from {base_path}")

if __name__ == "__main__":
    # Test the ensemble model
    print("Testing Ensemble Fraud Detection System...")
    
    # Load sample data
    df = pd.read_csv('../../data/raw/sample_transactions.csv')
    print(f"Loaded {len(df):,} transactions")
    
    # Create and train ensemble
    ensemble = EnsembleFraudDetector()
    metrics = ensemble.train(df)
    
    # Test predictions
    test_sample = df.sample(100, random_state=42)
    results = ensemble.predict(test_sample)
    
    print(f"\nPrediction Results:")
    print(f"High risk transactions: {(results['risk_category'] == 'high').sum()}")
    print(f"Medium risk transactions: {(results['risk_category'] == 'medium').sum()}")
    print(f"Low risk transactions: {(results['risk_category'] == 'low').sum()}")
    
    # Show performance if ground truth available
    if 'is_fraud' in test_sample.columns:
        performance = ensemble.get_model_performance(test_sample)
        print(f"\nModel Performance:")
        print(f"Accuracy: {performance['accuracy']:.4f}")
        print(f"Precision: {performance['precision']:.4f}")
        print(f"Recall: {performance['recall']:.4f}")

#!/usr/bin/env python3
"""Fraud detection service integrating ML models with API."""

import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path

# Add ml_models to path
ml_models_path = Path(__file__).parent.parent / "ml_models"
sys.path.append(str(ml_models_path))

from ensemble_model import EnsembleFraudDetector

class FraudDetectionService:
    def __init__(self):
        """Initialize fraud detection service."""
        self.ensemble_model = EnsembleFraudDetector()
        self.is_model_trained = False
        self.model_metrics = {}
        self.sample_data = None
        
    def initialize_models(self):
        """Train models with sample data if not already trained."""
        if self.is_model_trained:
            return self.model_metrics
            
        try:
            # Load sample data
            data_path = Path(__file__).parent.parent.parent / "data/raw/sample_transactions.csv"
            self.sample_data = pd.read_csv(data_path)
            
            print(f"🤖 Initializing fraud detection models with {len(self.sample_data):,} transactions...")
            
            # Train ensemble model
            self.model_metrics = self.ensemble_model.train(self.sample_data)
            self.is_model_trained = True
            
            print("✅ Fraud detection models initialized successfully!")
            return self.model_metrics
            
        except Exception as e:
            print(f"❌ Error initializing models: {e}")
            return {"error": str(e)}
    
    def predict_fraud(self, transaction_data):
        """Predict fraud for a single transaction or list of transactions."""
        if not self.is_model_trained:
            self.initialize_models()
            
        if not self.is_model_trained:
            return {"error": "Models not available"}
            
        try:
            # Convert to DataFrame if needed
            if isinstance(transaction_data, dict):
                df = pd.DataFrame([transaction_data])
            elif isinstance(transaction_data, list):
                df = pd.DataFrame(transaction_data)
            else:
                df = transaction_data
                
            # Make predictions
            results = self.ensemble_model.predict(df)
            
            # Format results for API response
            predictions = []
            for i, row in results.iterrows():
                prediction = {
                    "fraud_score": float(row['fraud_score']),
                    "risk_category": str(row['risk_category']),
                    "fraud_prediction": bool(row['fraud_prediction']),
                    "confidence": float(row['confidence']),
                    "recommendation": self._get_recommendation(row['fraud_score'])
                }
                predictions.append(prediction)
                
            return predictions if len(predictions) > 1 else predictions[0]
            
        except Exception as e:
            return {"error": f"Prediction failed: {str(e)}"}
    
    def get_fraud_stats(self):
        """Get overall fraud detection statistics."""
        if not self.is_model_trained:
            self.initialize_models()
            
        if not self.is_model_trained or self.sample_data is None:
            return {"error": "Models not available"}
            
        try:
            # Run predictions on all sample data
            results = self.ensemble_model.predict(self.sample_data)
            
            # Calculate statistics
            total_transactions = len(results)
            high_risk = (results['risk_category'] == 'high').sum()
            medium_risk = (results['risk_category'] == 'medium').sum()
            low_risk = (results['risk_category'] == 'low').sum()
            
            avg_fraud_score = results['fraud_score'].mean()
            fraud_predictions = results['fraud_prediction'].sum()
            
            stats = {
                "total_transactions": int(total_transactions),
                "fraud_detected": int(fraud_predictions),
                "fraud_rate": float(fraud_predictions / total_transactions * 100),
                "high_risk_count": int(high_risk),
                "medium_risk_count": int(medium_risk),
                "low_risk_count": int(low_risk),
                "average_fraud_score": float(avg_fraud_score),
                "model_accuracy": float(self.model_metrics.get('xgboost', {}).get('test_auc', 0) * 100),
                "false_positives": float(2.1),  # Placeholder - can be calculated properly later
                "model_status": "active"
            }
            
            return stats
            
        except Exception as e:
            return {"error": f"Statistics calculation failed: {str(e)}"}
    
    def get_recent_transactions(self, limit=10):
        """Get recent transactions with fraud predictions."""
        if not self.is_model_trained:
            self.initialize_models()
            
        if not self.is_model_trained or self.sample_data is None:
            return {"error": "Models not available"}
            
        try:
            # Get recent transactions (simulate by taking random sample)
            recent_data = self.sample_data.sample(n=min(limit, len(self.sample_data)))
            
            # Get predictions
            results = self.ensemble_model.predict(recent_data)
            
            # Combine data with predictions
            transactions = []
            for i, (_, transaction) in enumerate(recent_data.iterrows()):
                result = results.iloc[i]
                
                # Map risk category to status
                status_map = {'low': 'normal', 'medium': 'suspicious', 'high': 'fraud'}
                status = status_map.get(str(result['risk_category']), 'normal')
                
                tx = {
                    "id": str(transaction['transaction_id']),
                    "amount": float(transaction['amount']),
                    "status": status,
                    "timestamp": str(transaction['timestamp']),
                    "fraud_score": float(result['fraud_score']),
                    "risk_category": str(result['risk_category']),
                    "user_id": str(transaction['user_id']),
                    "merchant_id": str(transaction['merchant_id']),
                    "payment_method": str(transaction['payment_method']),
                    "device_type": str(transaction['device_type'])
                }
                transactions.append(tx)
                
            return sorted(transactions, key=lambda x: x['timestamp'], reverse=True)
            
        except Exception as e:
            return {"error": f"Transaction retrieval failed: {str(e)}"}
    
    def _get_recommendation(self, fraud_score):
        """Get recommendation based on fraud score."""
        if fraud_score >= 70:
            return "🚨 HIGH RISK: Block transaction and require manual review"
        elif fraud_score >= 40:
            return "⚠️ MEDIUM RISK: Flag for additional verification"
        else:
            return "✅ LOW RISK: Approve transaction"
    
    def get_model_performance(self):
        """Get detailed model performance metrics."""
        if not self.is_model_trained:
            return {"error": "Models not trained"}
            
        # Return the training metrics
        performance = {
            "isolation_forest": self.model_metrics.get('isolation_forest', {}),
            "xgboost": self.model_metrics.get('xgboost', {}),
            "ensemble_weights": self.model_metrics.get('ensemble_weights', {}),
            "status": "trained"
        }
        
        return performance

# Global instance
fraud_service = FraudDetectionService()

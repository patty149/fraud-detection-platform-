#!/usr/bin/env python3
"""Isolation Forest for anomaly detection in transactions."""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime

class IsolationForestDetector:
    def __init__(self, contamination=0.05, random_state=42):
        """
        Initialize Isolation Forest for fraud detection.
        
        Args:
            contamination: Expected proportion of outliers (fraud rate)
            random_state: Random seed for reproducibility
        """
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = None
        
    def engineer_features(self, df):
        """Create features for anomaly detection."""
        features = pd.DataFrame()
        
        # Basic transaction features
        features['amount'] = df['amount']
        features['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        features['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
        
        # Device type encoding
        device_mapping = {'mobile': 0, 'desktop': 1, 'tablet': 2}
        features['device_type'] = df['device_type'].map(device_mapping)
        
        # Payment method encoding
        payment_mapping = {'credit_card': 0, 'debit_card': 1, 'paypal': 2, 'apple_pay': 3}
        features['payment_method'] = df['payment_method'].map(payment_mapping)
        
        # User behavior features
        user_stats = df.groupby('user_id')['amount'].agg(['mean', 'std', 'count']).reset_index()
        user_stats.columns = ['user_id', 'user_avg_amount', 'user_amount_std', 'user_transaction_count']
        df_with_user = df.merge(user_stats, on='user_id', how='left')
        
        features['user_avg_amount'] = df_with_user['user_avg_amount'].fillna(0)
        features['user_amount_std'] = df_with_user['user_amount_std'].fillna(0)
        features['user_transaction_count'] = df_with_user['user_transaction_count'].fillna(1)
        
        # Amount deviation from user average
        features['amount_deviation'] = np.abs(features['amount'] - features['user_avg_amount'])
        
        # Merchant features
        merchant_stats = df.groupby('merchant_id')['amount'].agg(['mean', 'count']).reset_index()
        merchant_stats.columns = ['merchant_id', 'merchant_avg_amount', 'merchant_transaction_count']
        df_with_merchant = df.merge(merchant_stats, on='merchant_id', how='left')
        
        features['merchant_avg_amount'] = df_with_merchant['merchant_avg_amount'].fillna(0)
        features['merchant_transaction_count'] = df_with_merchant['merchant_transaction_count'].fillna(1)
        
        # Time-based features
        features['is_weekend'] = (features['day_of_week'] >= 5).astype(int)
        features['is_night'] = ((features['hour'] >= 22) | (features['hour'] <= 6)).astype(int)
        
        self.feature_names = features.columns.tolist()
        return features
    
    def train(self, df):
        """Train the isolation forest model."""
        print("🤖 Training Isolation Forest model...")
        
        # Engineer features
        X = self.engineer_features(df)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        self.is_trained = True
        
        # Calculate training metrics
        anomaly_scores = self.model.decision_function(X_scaled)
        predictions = self.model.predict(X_scaled)
        
        anomaly_count = (predictions == -1).sum()
        normal_count = (predictions == 1).sum()
        
        print(f"✅ Model trained successfully!")
        print(f"   - Normal transactions: {normal_count:,}")
        print(f"   - Anomalies detected: {anomaly_count:,}")
        print(f"   - Anomaly rate: {(anomaly_count / len(df)) * 100:.2f}%")
        
        return {
            'normal_count': int(normal_count),
            'anomaly_count': int(anomaly_count),
            'anomaly_rate': float((anomaly_count / len(df)) * 100)
        }
    
    def predict(self, df):
        """Predict anomalies for new transactions."""
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
            
        # Engineer features
        X = self.engineer_features(df)
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Get predictions and scores
        predictions = self.model.predict(X_scaled)
        anomaly_scores = self.model.decision_function(X_scaled)
        
        # Convert to fraud probabilities (0-1 scale)
        # Isolation forest gives negative scores for anomalies
        fraud_scores = 1 / (1 + np.exp(anomaly_scores))  # Sigmoid transformation
        
        results = pd.DataFrame({
            'is_anomaly': (predictions == -1).astype(int),
            'fraud_score': fraud_scores,
            'anomaly_score': anomaly_scores
        })
        
        return results
    
    def save_model(self, filepath):
        """Save the trained model."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
            
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        print(f"✅ Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load a trained model."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
            
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.is_trained = model_data['is_trained']
        
        print(f"✅ Model loaded from {filepath}")

if __name__ == "__main__":
    # Test the model with sample data
    print("Testing Isolation Forest Detector...")
    
    # Load sample data
    df = pd.read_csv('../../data/raw/sample_transactions.csv')
    print(f"Loaded {len(df):,} transactions")
    
    # Create and train detector
    detector = IsolationForestDetector()
    metrics = detector.train(df)
    
    # Make predictions
    results = detector.predict(df.head(100))  # Test on first 100 transactions
    print(f"Predicted {results['is_anomaly'].sum()} anomalies out of 100 test transactions")

#!/usr/bin/env python3
"""XGBoost classifier for supervised fraud detection."""

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import joblib
import os

class XGBoostFraudDetector:
    def __init__(self, random_state=42):
        """Initialize XGBoost classifier for fraud detection."""
        self.model = xgb.XGBClassifier(
            objective='binary:logistic',
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=random_state,
            scale_pos_weight=19  # Handle class imbalance (95% normal, 5% fraud)
        )
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = None
    
    def engineer_features(self, df):
        """Create features for supervised learning."""
        features = pd.DataFrame()
        
        # Basic transaction features
        features['amount'] = df['amount']
        features['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        features['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
        features['day_of_month'] = pd.to_datetime(df['timestamp']).dt.day
        
        # Categorical features
        categorical_cols = ['device_type', 'payment_method', 'currency']
        for col in categorical_cols:
            if col in df.columns:
                if not self.is_trained:
                    # Fit encoder during training
                    self.label_encoders[col] = LabelEncoder()
                    features[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df[col].astype(str))
                else:
                    # Transform during prediction
                    # Handle unknown categories
                    known_categories = self.label_encoders[col].classes_
                    df[col] = df[col].astype(str).apply(
                        lambda x: x if x in known_categories else known_categories[0]
                    )
                    features[f'{col}_encoded'] = self.label_encoders[col].transform(df[col])
        
        # User behavior features
        user_stats = df.groupby('user_id')['amount'].agg(['mean', 'std', 'count', 'sum']).reset_index()
        user_stats.columns = ['user_id', 'user_avg_amount', 'user_amount_std', 'user_tx_count', 'user_total_amount']
        df_with_user = df.merge(user_stats, on='user_id', how='left')
        
        features['user_avg_amount'] = df_with_user['user_avg_amount'].fillna(df['amount'].mean())
        features['user_amount_std'] = df_with_user['user_amount_std'].fillna(0)
        features['user_tx_count'] = df_with_user['user_tx_count'].fillna(1)
        features['user_total_amount'] = df_with_user['user_total_amount'].fillna(df['amount'])
        
        # Amount-based features
        features['amount_zscore'] = (features['amount'] - features['user_avg_amount']) / (features['user_amount_std'] + 1e-8)
        features['amount_log'] = np.log1p(features['amount'])
        features['is_high_amount'] = (features['amount'] > features['amount'].quantile(0.95)).astype(int)
        
        # Merchant features
        merchant_stats = df.groupby('merchant_id')['amount'].agg(['mean', 'count']).reset_index()
        merchant_stats.columns = ['merchant_id', 'merchant_avg_amount', 'merchant_tx_count']
        df_with_merchant = df.merge(merchant_stats, on='merchant_id', how='left')
        
        features['merchant_avg_amount'] = df_with_merchant['merchant_avg_amount'].fillna(df['amount'].mean())
        features['merchant_tx_count'] = df_with_merchant['merchant_tx_count'].fillna(1)
        
        # Time-based features
        features['is_weekend'] = (features['day_of_week'] >= 5).astype(int)
        features['is_night'] = ((features['hour'] >= 22) | (features['hour'] <= 6)).astype(int)
        features['is_business_hours'] = ((features['hour'] >= 9) & (features['hour'] <= 17)).astype(int)
        
        # Velocity features (transactions per user in recent time)
        features['user_velocity'] = features['user_tx_count'] / 7  # Avg transactions per day
        features['is_frequent_user'] = (features['user_tx_count'] > 10).astype(int)
        
        self.feature_names = features.columns.tolist()
        return features
    
    def train(self, df):
        """Train the XGBoost model."""
        print("🤖 Training XGBoost classifier...")
        
        if 'is_fraud' not in df.columns:
            raise ValueError("Training data must contain 'is_fraud' column")
        
        # Engineer features
        X = self.engineer_features(df)
        y = df['is_fraud']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate model
        train_pred = self.model.predict(X_train_scaled)
        test_pred = self.model.predict(X_test_scaled)
        
        train_proba = self.model.predict_proba(X_train_scaled)[:, 1]
        test_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Calculate metrics
        train_auc = roc_auc_score(y_train, train_proba)
        test_auc = roc_auc_score(y_test, test_proba)
        
        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(y_test, test_pred).ravel()
        
        metrics = {
            'train_auc': float(train_auc),
            'test_auc': float(test_auc),
            'precision': float(tp / (tp + fp)) if (tp + fp) > 0 else 0,
            'recall': float(tp / (tp + fn)) if (tp + fn) > 0 else 0,
            'true_positives': int(tp),
            'false_positives': int(fp),
            'true_negatives': int(tn),
            'false_negatives': int(fn)
        }
        
        print(f"✅ XGBoost model trained successfully!")
        print(f"   - Train AUC: {train_auc:.4f}")
        print(f"   - Test AUC: {test_auc:.4f}")
        print(f"   - Precision: {metrics['precision']:.4f}")
        print(f"   - Recall: {metrics['recall']:.4f}")
        
        return metrics
    
    def predict(self, df):
        """Predict fraud for new transactions."""
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Engineer features
        X = self.engineer_features(df)
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        fraud_probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        results = pd.DataFrame({
            'is_fraud_pred': predictions,
            'fraud_probability': fraud_probabilities,
            'fraud_score': fraud_probabilities * 100  # 0-100 scale
        })
        
        return results
    
    def get_feature_importance(self):
        """Get feature importance from trained model."""
        if not self.is_trained:
            raise ValueError("Model must be trained to get feature importance")
        
        importance = self.model.feature_importances_
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        return feature_importance
    
    def save_model(self, filepath):
        """Save the trained model."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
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
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        self.is_trained = model_data['is_trained']
        
        print(f"✅ Model loaded from {filepath}")

if __name__ == "__main__":
    # Test the model with sample data
    print("Testing XGBoost Fraud Detector...")
    
    # Load sample data
    df = pd.read_csv('../../data/raw/sample_transactions.csv')
    print(f"Loaded {len(df):,} transactions")
    
    # Create and train detector
    detector = XGBoostFraudDetector()
    metrics = detector.train(df)
    
    # Make predictions
    results = detector.predict(df.head(100))
    fraud_predictions = results['is_fraud_pred'].sum()
    print(f"Predicted {fraud_predictions} fraud cases out of 100 test transactions")
    
    # Show feature importance
    importance = detector.get_feature_importance()
    print("\nTop 5 most important features:")
    print(importance.head())

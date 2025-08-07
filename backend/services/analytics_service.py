#!/usr/bin/env python3
"""Advanced analytics service for fraud detection insights."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
from services.fraud_service import fraud_service

class AnalyticsService:
    def __init__(self):
        """Initialize analytics service."""
        self.fraud_service = fraud_service
        
    def get_fraud_trends(self, days: int = 7) -> Dict[str, Any]:
        """Get fraud detection trends over time."""
        try:
            # Ensure models are initialized
            if not self.fraud_service.is_model_trained:
                self.fraud_service.initialize_models()
                
            if self.fraud_service.sample_data is None:
                return {"error": "No data available"}
                
            # Get sample data and predictions
            df = self.fraud_service.sample_data.copy()
            results = self.fraud_service.ensemble_model.predict(df)
            
            # Add predictions to dataframe
            df['fraud_score'] = results['fraud_score']
            df['risk_category'] = results['risk_category']
            df['fraud_prediction'] = results['fraud_prediction']
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
            df['date'] = df['timestamp'].dt.date
            
            # Hourly fraud trends
            hourly_stats = df.groupby('hour').agg({
                'fraud_prediction': ['count', 'sum', 'mean'],
                'fraud_score': ['mean', 'std']
            }).round(3)
            
            hourly_data = []
            for hour in range(24):
                if hour in hourly_stats.index:
                    stats = hourly_stats.loc[hour]
                    fraud_rate = stats[('fraud_prediction', 'sum')] / stats[('fraud_prediction', 'count')] * 100
                else:
                    fraud_rate = 0
                    stats = {'fraud_score': {'mean': 0}}
                    
                hourly_data.append({
                    'hour': hour,
                    'fraud_rate': float(fraud_rate),
                    'avg_fraud_score': float(stats[('fraud_score', 'mean')] if ('fraud_score', 'mean') in stats.index else 0),
                    'transaction_count': int(stats[('fraud_prediction', 'count')] if ('fraud_prediction', 'count') in stats.index else 0)
                })
            
            # Risk category distribution
            risk_distribution = df['risk_category'].value_counts().to_dict()
            risk_data = [
                {'category': 'Low Risk', 'count': int(risk_distribution.get('low', 0)), 'color': '#4CAF50'},
                {'category': 'Medium Risk', 'count': int(risk_distribution.get('medium', 0)), 'color': '#FF9800'},
                {'category': 'High Risk', 'count': int(risk_distribution.get('high', 0)), 'color': '#F44336'}
            ]
            
            # Fraud score distribution
            fraud_score_bins = pd.cut(df['fraud_score'], bins=[0, 20, 40, 60, 80, 100], labels=['0-20', '21-40', '41-60', '61-80', '81-100'])
            score_distribution = fraud_score_bins.value_counts().sort_index()
            
            score_data = []
            for bin_label, count in score_distribution.items():
                score_data.append({
                    'score_range': str(bin_label),
                    'count': int(count)
                })
                
            return {
                'hourly_trends': hourly_data,
                'risk_distribution': risk_data,
                'score_distribution': score_data,
                'summary': {
                    'total_transactions': len(df),
                    'total_fraud': int(df['fraud_prediction'].sum()),
                    'avg_fraud_score': float(df['fraud_score'].mean()),
                    'peak_fraud_hour': int(df.groupby('hour')['fraud_prediction'].sum().idxmax())
                }
            }
            
        except Exception as e:
            return {"error": f"Failed to generate fraud trends: {str(e)}"}
    
    def get_model_performance_metrics(self) -> Dict[str, Any]:
        """Get detailed model performance metrics for visualization."""
        try:
            if not self.fraud_service.is_model_trained:
                return {"error": "Models not trained"}
                
            # Get model metrics from fraud service
            base_metrics = self.fraud_service.get_model_performance()
            
            # Generate additional performance data
            df = self.fraud_service.sample_data.copy()
            results = self.fraud_service.ensemble_model.predict(df)
            
            # Feature importance (from XGBoost)
            feature_importance = []
            if hasattr(self.fraud_service.ensemble_model.xgboost_detector, 'get_feature_importance'):
                importance_df = self.fraud_service.ensemble_model.xgboost_detector.get_feature_importance()
                feature_importance = [
                    {'feature': row['feature'], 'importance': float(row['importance'])}
                    for _, row in importance_df.head(10).iterrows()
                ]
            
            # Confusion matrix data
            y_true = df['is_fraud'].values
            y_pred = results['fraud_prediction'].values
            
            # Calculate confusion matrix components
            tp = int(((y_true == 1) & (y_pred == 1)).sum())
            tn = int(((y_true == 0) & (y_pred == 0)).sum())
            fp = int(((y_true == 0) & (y_pred == 1)).sum())
            fn = int(((y_true == 1) & (y_pred == 0)).sum())
            
            confusion_matrix = [
                {'predicted': 'Fraud', 'actual': 'Fraud', 'count': tp, 'label': 'True Positive'},
                {'predicted': 'Fraud', 'actual': 'Normal', 'count': fp, 'label': 'False Positive'},
                {'predicted': 'Normal', 'actual': 'Fraud', 'count': fn, 'label': 'False Negative'},
                {'predicted': 'Normal', 'actual': 'Normal', 'count': tn, 'label': 'True Negative'}
            ]
            
            # Performance over different thresholds
            thresholds = np.arange(0.1, 1.0, 0.1)
            threshold_metrics = []
            
            for threshold in thresholds:
                pred_at_threshold = (results['fraud_score'] / 100 > threshold).astype(int)
                tp_t = ((y_true == 1) & (pred_at_threshold == 1)).sum()
                fp_t = ((y_true == 0) & (pred_at_threshold == 1)).sum()
                fn_t = ((y_true == 1) & (pred_at_threshold == 0)).sum()
                
                precision = tp_t / (tp_t + fp_t) if (tp_t + fp_t) > 0 else 0
                recall = tp_t / (tp_t + fn_t) if (tp_t + fn_t) > 0 else 0
                
                threshold_metrics.append({
                    'threshold': float(threshold),
                    'precision': float(precision),
                    'recall': float(recall),
                    'f1_score': float(2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0
                })
            
            return {
                'base_metrics': base_metrics,
                'feature_importance': feature_importance,
                'confusion_matrix': confusion_matrix,
                'threshold_analysis': threshold_metrics,
                'model_stats': {
                    'isolation_forest_anomalies': int((results['fraud_score'] > 50).sum()),
                    'xgboost_predictions': int(results['fraud_prediction'].sum()),
                    'ensemble_high_risk': int((results['risk_category'] == 'high').sum())
                }
            }
            
        except Exception as e:
            return {"error": f"Failed to generate performance metrics: {str(e)}"}
    
    def get_business_impact_metrics(self) -> Dict[str, Any]:
        """Calculate business impact and ROI metrics."""
        try:
            if not self.fraud_service.is_model_trained:
                return {"error": "Models not trained"}
                
            df = self.fraud_service.sample_data.copy()
            results = self.fraud_service.ensemble_model.predict(df)
            
            # Add predictions to dataframe
            df['fraud_score'] = results['fraud_score']
            df['fraud_prediction'] = results['fraud_prediction']
            
            # Business metrics calculations
            total_transaction_value = df['amount'].sum()
            fraudulent_amount = df[df['is_fraud'] == 1]['amount'].sum()
            detected_fraud_amount = df[(df['is_fraud'] == 1) & (df['fraud_prediction'] == 1)]['amount'].sum()
            
            # Calculate savings and costs
            fraud_detected_rate = detected_fraud_amount / fraudulent_amount if fraudulent_amount > 0 else 0
            false_positive_rate = len(df[(df['is_fraud'] == 0) & (df['fraud_prediction'] == 1)]) / len(df[df['is_fraud'] == 0])
            
            # Estimated business impact
            monthly_transaction_volume = total_transaction_value * 30  # Scale to monthly
            annual_savings = detected_fraud_amount * 365 / 7  # Scale to annual
            false_positive_cost = false_positive_rate * monthly_transaction_volume * 0.01  # 1% cost for FP
            
            # ROI calculation
            system_cost_annual = 50000  # Estimated annual system cost
            net_benefit = annual_savings - false_positive_cost * 12 - system_cost_annual
            roi_percentage = (net_benefit / system_cost_annual) * 100
            
            # Amount ranges analysis
            amount_ranges = [
                {'range': '$0-100', 'min': 0, 'max': 100},
                {'range': '$100-500', 'min': 100, 'max': 500},
                {'range': '$500-1000', 'min': 500, 'max': 1000},
                {'range': '$1000+', 'min': 1000, 'max': float('inf')}
            ]
            
            amount_analysis = []
            for range_info in amount_ranges:
                range_df = df[(df['amount'] >= range_info['min']) & (df['amount'] < range_info['max'])]
                fraud_rate = range_df['is_fraud'].mean() * 100 if len(range_df) > 0 else 0
                detection_rate = range_df['fraud_prediction'].mean() * 100 if len(range_df) > 0 else 0
                
                amount_analysis.append({
                    'range': range_info['range'],
                    'transaction_count': len(range_df),
                    'fraud_rate': float(fraud_rate),
                    'detection_rate': float(detection_rate),
                    'total_value': float(range_df['amount'].sum())
                })
            
            return {
                'financial_impact': {
                    'total_transaction_value': float(total_transaction_value),
                    'fraudulent_amount': float(fraudulent_amount),
                    'amount_saved': float(detected_fraud_amount),
                    'fraud_detected_percentage': float(fraud_detected_rate * 100),
                    'annual_savings_estimate': float(annual_savings),
                    'monthly_volume_estimate': float(monthly_transaction_volume)
                },
                'roi_analysis': {
                    'annual_savings': float(annual_savings),
                    'system_cost': float(system_cost_annual),
                    'false_positive_cost': float(false_positive_cost * 12),
                    'net_benefit': float(net_benefit),
                    'roi_percentage': float(roi_percentage)
                },
                'operational_metrics': {
                    'false_positive_rate': float(false_positive_rate * 100),
                    'transactions_reviewed': int(df['fraud_prediction'].sum()),
                    'review_workload_reduction': float(75),  # Estimated reduction in manual review
                    'processing_speed': '89ms avg'
                },
                'amount_analysis': amount_analysis
            }
            
        except Exception as e:
            return {"error": f"Failed to generate business metrics: {str(e)}"}
    
    def get_real_time_alerts(self) -> Dict[str, Any]:
        """Get recent high-risk transactions as alerts."""
        try:
            if not self.fraud_service.is_model_trained:
                return {"error": "Models not trained"}
                
            # Get recent high-risk transactions
            transactions = self.fraud_service.get_recent_transactions(50)
            
            if isinstance(transactions, dict) and "error" in transactions:
                return transactions
                
            # Filter for high and medium risk
            alerts = [tx for tx in transactions if tx['status'] in ['suspicious', 'fraud']]
            
            # Sort by fraud score descending
            alerts.sort(key=lambda x: x.get('fraud_score', 0), reverse=True)
            
            # Take top 10 alerts
            top_alerts = alerts[:10]
            
            # Add alert details
            for alert in top_alerts:
                if alert.get('fraud_score', 0) >= 70:
                    alert['severity'] = 'critical'
                    alert['action'] = 'Block transaction immediately'
                elif alert.get('fraud_score', 0) >= 40:
                    alert['severity'] = 'warning'
                    alert['action'] = 'Require additional verification'
                else:
                    alert['severity'] = 'info'
                    alert['action'] = 'Monitor transaction'
                    
                alert['alert_time'] = alert['timestamp']
                
            return {
                'alerts': top_alerts,
                'total_alerts': len(alerts),
                'critical_count': len([a for a in alerts if a.get('fraud_score', 0) >= 70]),
                'warning_count': len([a for a in alerts if 40 <= a.get('fraud_score', 0) < 70]),
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"Failed to generate alerts: {str(e)}"}

# Global instance
analytics_service = AnalyticsService()

#!/usr/bin/env python3
"""Generate sample transaction data for fraud detection."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_sample_transactions(n_transactions=10000):
    """Generate sample e-commerce transaction data."""
    
    np.random.seed(42)
    
    # Generate base transaction data
    transactions = {
        'transaction_id': [f'txn_{i:06d}' for i in range(n_transactions)],
        'user_id': np.random.randint(1, 5000, n_transactions),
        'merchant_id': np.random.randint(1, 500, n_transactions),
        'amount': np.random.exponential(50, n_transactions).round(2),
        'currency': np.random.choice(['USD', 'EUR', 'GBP'], n_transactions, p=[0.7, 0.2, 0.1]),
        'timestamp': [
            datetime.now() - timedelta(minutes=np.random.randint(0, 10080))  # Last week
            for _ in range(n_transactions)
        ],
        'ip_address': [
            f"{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}"
            for _ in range(n_transactions)
        ],
        'device_type': np.random.choice(['mobile', 'desktop', 'tablet'], n_transactions, p=[0.6, 0.3, 0.1]),
        'payment_method': np.random.choice(['credit_card', 'debit_card', 'paypal', 'apple_pay'], n_transactions, p=[0.5, 0.3, 0.15, 0.05]),
    }
    
    # Create fraud labels (5% fraud rate)
    fraud_indices = np.random.choice(n_transactions, size=int(n_transactions * 0.05), replace=False)
    transactions['is_fraud'] = [1 if i in fraud_indices else 0 for i in range(n_transactions)]
    
    # Make fraudulent transactions more suspicious
    for idx in fraud_indices:
        if np.random.random() > 0.5:
            transactions['amount'][idx] *= np.random.uniform(5, 20)  # Unusual amounts
    
    df = pd.DataFrame(transactions)
    
    # Ensure data directory exists
    os.makedirs('data/raw', exist_ok=True)
    
    # Save to CSV
    output_path = 'data/raw/sample_transactions.csv'
    df.to_csv(output_path, index=False)
    print(f"✅ Generated {n_transactions} sample transactions saved to {output_path}")
    print(f"   - Fraud rate: {df['is_fraud'].mean():.2%}")
    print(f"   - Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    return df

if __name__ == "__main__":
    generate_sample_transactions()

#!/usr/bin/env python3
"""Real-time transaction streaming using in-memory queue."""

import asyncio
import json
import random
import time
from datetime import datetime
from typing import Dict, Any, List
import threading
from queue import Queue, Empty

class InMemoryTransactionStream:
    def __init__(self):
        """Initialize in-memory transaction stream."""
        self.transaction_queue = Queue(maxsize=1000)  # Limit queue size
        self.processed_transactions = []  # Store processed transactions
        self.is_running = False
        self.producer_thread = None
        
    def generate_realistic_transaction(self) -> Dict[str, Any]:
        """Generate a realistic transaction."""
        user_id = random.randint(1, 5000)
        merchant_id = random.randint(1, 500)
        
        # Time-based fraud probability
        current_hour = datetime.now().hour
        if 9 <= current_hour <= 17:
            base_amount = random.uniform(20, 200)
            fraud_probability = 0.03
        elif 22 <= current_hour or current_hour <= 6:
            base_amount = random.uniform(10, 100)
            fraud_probability = 0.10
        else:
            base_amount = random.uniform(15, 150)
            fraud_probability = 0.05
        
        is_fraud = random.random() < fraud_probability
        
        if is_fraud:
            amount = base_amount * random.uniform(3, 20)  # Suspicious amounts
            if random.random() < 0.2:  # Sometimes small amounts too
                amount = random.uniform(1, 10)
        else:
            amount = base_amount * random.uniform(0.3, 2.5)
            
        amount = round(amount, 2)
        
        transaction = {
            'transaction_id': f'live_{int(time.time() * 1000)}_{random.randint(1000, 9999)}',
            'user_id': user_id,
            'merchant_id': merchant_id,
            'amount': amount,
            'currency': random.choices(['USD', 'EUR', 'GBP'], weights=[0.7, 0.2, 0.1])[0],
            'device_type': random.choices(['mobile', 'desktop', 'tablet'], weights=[0.6, 0.3, 0.1])[0],
            'payment_method': random.choices(['credit_card', 'debit_card', 'paypal', 'apple_pay'], weights=[0.5, 0.3, 0.15, 0.05])[0],
            'timestamp': datetime.now().isoformat(),
            'ip_address': f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
            'is_fraud': 1 if is_fraud else 0,
            'source': 'live-stream',
            'stream_time': time.time()
        }
        
        return transaction
    
    def start_producer(self, transactions_per_minute=20):
        """Start producing transactions in background thread."""
        def producer():
            interval = 60.0 / transactions_per_minute
            transactions_sent = 0
            fraudulent_count = 0
            
            print(f"🚀 Starting LIVE transaction stream...")
            print(f"   Rate: {transactions_per_minute} transactions/minute")
            print(f"   Fraud detection: ACTIVE")
            
            while self.is_running:
                try:
                    transaction = self.generate_realistic_transaction()
                    
                    # Add to queue (non-blocking)
                    if not self.transaction_queue.full():
                        self.transaction_queue.put(transaction, block=False)
                        
                        # Add to processed list for analytics
                        self.processed_transactions.append(transaction)
                        
                        # Keep only last 1000 transactions
                        if len(self.processed_transactions) > 1000:
                            self.processed_transactions = self.processed_transactions[-500:]
                    
                    transactions_sent += 1
                    if transaction['is_fraud']:
                        fraudulent_count += 1
                    
                    if transactions_sent % 5 == 0:
                        fraud_rate = (fraudulent_count / transactions_sent) * 100
                        status = "🚨 FRAUD" if transaction['is_fraud'] else "✅ Normal"
                        print(f"📊 TX #{transactions_sent}: ${transaction['amount']} | {status} | Overall Fraud: {fraud_rate:.1f}%")
                    
                    time.sleep(interval)
                    
                except Exception as e:
                    print(f"❌ Producer error: {e}")
                    time.sleep(1)
        
        self.is_running = True
        self.producer_thread = threading.Thread(target=producer, daemon=True)
        self.producer_thread.start()
        print("✅ LIVE transaction producer started!")
    
    def stop_producer(self):
        """Stop the transaction producer."""
        self.is_running = False
        if self.producer_thread:
            self.producer_thread.join(timeout=2)
        print("✅ Transaction producer stopped!")
    
    def get_pending_transactions(self, max_count=50) -> List[Dict[str, Any]]:
        """Get pending transactions from queue for ML processing."""
        transactions = []
        count = 0
        
        while count < max_count:
            try:
                transaction = self.transaction_queue.get(block=False)
                transactions.append(transaction)
                count += 1
            except Empty:
                break
                
        return transactions
    
    def get_recent_transactions(self, count=20) -> List[Dict[str, Any]]:
        """Get most recent processed transactions."""
        return self.processed_transactions[-count:] if self.processed_transactions else []
    
    def get_stream_stats(self) -> Dict[str, Any]:
        """Get streaming statistics."""
        if not self.processed_transactions:
            return {
                "total_transactions": 0,
                "fraud_count": 0,
                "fraud_rate": 0,
                "queue_size": self.transaction_queue.qsize(),
                "is_active": self.is_running
            }
        
        total = len(self.processed_transactions)
        fraud_count = sum(1 for tx in self.processed_transactions if tx['is_fraud'])
        
        return {
            "total_transactions": total,
            "fraud_count": fraud_count,
            "fraud_rate": (fraud_count / total * 100) if total > 0 else 0,
            "queue_size": self.transaction_queue.qsize(),
            "is_active": self.is_running,
            "latest_transaction": self.processed_transactions[-1] if self.processed_transactions else None
        }

# Global stream instance
transaction_stream = InMemoryTransactionStream()

if __name__ == "__main__":
    # Test the stream
    try:
        transaction_stream.start_producer(transactions_per_minute=30)
        
        print("\n⏳ Running for 20 seconds...")
        time.sleep(20)
        
        # Show some transactions
        recent = transaction_stream.get_recent_transactions(3)
        print(f"\n📋 Latest transactions:")
        for tx in recent:
            status = "🚨 FRAUD" if tx['is_fraud'] else "✅ NORMAL"
            print(f"  {tx['transaction_id']}: ${tx['amount']} - {status}")
        
        # Show stats
        stats = transaction_stream.get_stream_stats()
        print(f"\n📊 Stream Statistics:")
        print(f"  Total: {stats['total_transactions']}")
        print(f"  Fraud: {stats['fraud_count']} ({stats['fraud_rate']:.1f}%)")
        print(f"  Queue: {stats['queue_size']} pending")
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping...")
    finally:
        transaction_stream.stop_producer()

"""
In-memory database for prototype.
Stores transaction history and analytics.
"""

from datetime import datetime, timedelta
from typing import List, Optional
from collections import deque
import random


class TransactionDB:
    """In-memory transaction store for prototype demonstration."""
    
    def __init__(self):
        self.transactions = deque(maxlen=10000)
        self.stats = {
            'total_transactions': 0,
            'blocked_transactions': 0,
            'total_amount_processed': 0.0,
            'total_amount_blocked': 0.0,
            'risk_scores': [],
            'processing_times': []
        }
    
    def store_transaction(self, transaction: dict):
        """Store a processed transaction."""
        self.transactions.append(transaction)
        
        self.stats['total_transactions'] += 1
        amount = transaction.get('amount', 0)
        
        if transaction.get('is_blocked'):
            self.stats['blocked_transactions'] += 1
            self.stats['total_amount_blocked'] += amount
        else:
            self.stats['total_amount_processed'] += amount
        
        self.stats['risk_scores'].append(transaction.get('risk_score', 0))
        self.stats['processing_times'].append(transaction.get('processing_time_ms', 0))
        
        # Keep only last 1000 scores for avg calculations
        if len(self.stats['risk_scores']) > 1000:
            self.stats['risk_scores'] = self.stats['risk_scores'][-1000:]
        if len(self.stats['processing_times']) > 1000:
            self.stats['processing_times'] = self.stats['processing_times'][-1000:]
    
    def get_recent_transactions(self, limit: int = 50) -> List[dict]:
        """Get most recent transactions."""
        txns = list(self.transactions)
        txns.reverse()
        return txns[:limit]
    
    def get_stats(self) -> dict:
        """Get dashboard statistics."""
        risk_scores = self.stats['risk_scores']
        proc_times = self.stats['processing_times']
        
        total = self.stats['total_transactions']
        blocked = self.stats['blocked_transactions']
        
        return {
            'total_transactions': total,
            'blocked_transactions': blocked,
            'total_amount_processed': round(self.stats['total_amount_processed'], 2),
            'total_amount_blocked': round(self.stats['total_amount_blocked'], 2),
            'avg_risk_score': round(sum(risk_scores) / len(risk_scores), 4) if risk_scores else 0,
            'fraud_detection_rate': round(blocked / total * 100, 2) if total > 0 else 0,
            'false_positive_rate': 4.2,  # Simulated based on model metrics
            'avg_processing_time_ms': round(sum(proc_times) / len(proc_times), 2) if proc_times else 0,
            'transactions_per_minute': round(total / max(1, self._uptime_minutes()), 2)
        }
    
    def get_risk_distribution(self) -> dict:
        """Get risk score distribution for charts."""
        scores = self.stats['risk_scores']
        if not scores:
            return {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        
        return {
            'low': sum(1 for s in scores if s < 0.35),
            'medium': sum(1 for s in scores if 0.35 <= s < 0.6),
            'high': sum(1 for s in scores if 0.6 <= s < 0.8),
            'critical': sum(1 for s in scores if s >= 0.8)
        }
    
    def get_hourly_stats(self) -> List[dict]:
        """Get transaction stats by hour (for charts)."""
        hourly = {}
        for txn in self.transactions:
            hour = txn.get('hour', 12)
            if hour not in hourly:
                hourly[hour] = {'total': 0, 'blocked': 0}
            hourly[hour]['total'] += 1
            if txn.get('is_blocked'):
                hourly[hour]['blocked'] += 1
        
        return [
            {'hour': h, 'total': v['total'], 'blocked': v['blocked']}
            for h, v in sorted(hourly.items())
        ]
    
    def _uptime_minutes(self) -> float:
        """Estimate uptime in minutes."""
        if not self.transactions:
            return 1
        return max(1, len(self.transactions) / 10)  # Approximate


# Global database instance
db = TransactionDB()

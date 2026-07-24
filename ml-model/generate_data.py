"""
Synthetic UPI Transaction Data Generator
Generates realistic transaction data with fraud labels for model training.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)


def generate_synthetic_data(n_transactions=50000, fraud_ratio=0.03):
    """Generate synthetic UPI transaction data with realistic patterns."""
    
    print(f"Generating {n_transactions} synthetic transactions (fraud ratio: {fraud_ratio*100}%)")
    
    n_fraud = int(n_transactions * fraud_ratio)
    n_legit = n_transactions - n_fraud
    
    # User pool
    n_users = 5000
    user_ids = [f"USER_{i:05d}" for i in range(n_users)]
    
    # Merchant categories
    merchant_categories = [
        'grocery', 'fuel', 'restaurant', 'online_shopping', 'utility_bill',
        'entertainment', 'travel', 'healthcare', 'education', 'transfer_p2p'
    ]
    
    # Device types
    device_types = ['android', 'ios']
    
    # Cities
    cities = [
        'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata',
        'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow'
    ]
    
    # UPI apps
    upi_apps = ['GooglePay', 'PhonePe', 'Paytm', 'BHIM', 'AmazonPay']
    
    transactions = []
    
    # Generate legitimate transactions
    print("Generating legitimate transactions...")
    for i in range(n_legit):
        user_id = random.choice(user_ids)
        
        # Normal transaction patterns
        hour = np.random.choice(24, p=_get_normal_hour_distribution())
        amount = _get_normal_amount(random.choice(merchant_categories))
        
        txn = {
            'transaction_id': f"TXN_{i:08d}",
            'user_id': user_id,
            'timestamp': _random_timestamp(hour),
            'amount': round(amount, 2),
            'merchant_category': random.choice(merchant_categories),
            'device_type': random.choice(device_types),
            'device_fingerprint': f"DEV_{hash(user_id) % 10000:04d}",
            'city': random.choice(cities[:5]),  # Users mostly in top 5 cities
            'upi_app': random.choice(upi_apps),
            'is_new_device': 0,
            'transaction_frequency_1h': np.random.randint(0, 5),
            'transaction_frequency_24h': np.random.randint(1, 15),
            'avg_transaction_amount_30d': round(np.random.uniform(200, 5000), 2),
            'distance_from_usual_location_km': round(np.random.exponential(5), 2),
            'time_since_last_transaction_min': round(np.random.exponential(120), 2),
            'is_international': 0,
            'beneficiary_is_new': np.random.choice([0, 1], p=[0.85, 0.15]),
            'session_duration_sec': np.random.randint(10, 300),
            'failed_attempts_24h': np.random.choice([0, 1, 2], p=[0.8, 0.15, 0.05]),
            'is_fraud': 0
        }
        transactions.append(txn)
    
    # Generate fraudulent transactions
    print("Generating fraudulent transactions...")
    for i in range(n_fraud):
        user_id = random.choice(user_ids)
        fraud_type = random.choice(['high_amount', 'unusual_time', 'new_device', 'rapid_fire', 'geo_anomaly'])
        
        txn = _generate_fraud_transaction(i + n_legit, user_id, fraud_type, merchant_categories, cities, upi_apps)
        transactions.append(txn)
    
    # Shuffle and create DataFrame
    random.shuffle(transactions)
    df = pd.DataFrame(transactions)
    
    # Save to CSV
    os.makedirs('../data', exist_ok=True)
    output_path = '../data/upi_transactions.csv'
    df.to_csv(output_path, index=False)
    
    print(f"\nDataset saved to: {output_path}")
    print(f"Total transactions: {len(df)}")
    print(f"Legitimate: {len(df[df['is_fraud'] == 0])}")
    print(f"Fraudulent: {len(df[df['is_fraud'] == 1])}")
    print(f"\nFeature columns: {list(df.columns)}")
    print(f"\nSample data:")
    print(df.head())
    
    return df


def _get_normal_hour_distribution():
    """Normal transaction hour distribution - peaks during business hours."""
    hours = np.zeros(24)
    # Morning peak (8-11)
    hours[8:12] = 0.08
    # Afternoon (12-17)
    hours[12:18] = 0.07
    # Evening peak (18-21)
    hours[18:22] = 0.09
    # Night (22-7) - low activity
    hours[22:24] = 0.02
    hours[0:8] = 0.01
    # Normalize
    hours = hours / hours.sum()
    return hours


def _get_normal_amount(category):
    """Get realistic transaction amount based on merchant category."""
    amount_ranges = {
        'grocery': (50, 2000),
        'fuel': (200, 5000),
        'restaurant': (100, 3000),
        'online_shopping': (200, 10000),
        'utility_bill': (100, 5000),
        'entertainment': (100, 2000),
        'travel': (500, 15000),
        'healthcare': (200, 10000),
        'education': (1000, 50000),
        'transfer_p2p': (100, 20000)
    }
    low, high = amount_ranges.get(category, (100, 5000))
    return np.random.lognormal(np.log(low + (high - low) * 0.3), 0.5)


def _random_timestamp(hour):
    """Generate random timestamp within last 90 days."""
    base_date = datetime(2026, 7, 1)
    days_back = random.randint(0, 90)
    minutes = random.randint(0, 59)
    seconds = random.randint(0, 59)
    return (base_date - timedelta(days=days_back)).replace(
        hour=hour, minute=minutes, second=seconds
    ).isoformat()


def _generate_fraud_transaction(idx, user_id, fraud_type, categories, cities, upi_apps):
    """Generate a fraudulent transaction based on fraud pattern type."""
    
    base_txn = {
        'transaction_id': f"TXN_{idx:08d}",
        'user_id': user_id,
        'merchant_category': random.choice(categories),
        'upi_app': random.choice(upi_apps),
        'is_fraud': 1
    }
    
    if fraud_type == 'high_amount':
        base_txn.update({
            'timestamp': _random_timestamp(random.randint(0, 23)),
            'amount': round(np.random.uniform(50000, 200000), 2),
            'device_type': random.choice(['android', 'ios']),
            'device_fingerprint': f"DEV_{random.randint(10000, 99999):05d}",
            'city': random.choice(cities),
            'is_new_device': np.random.choice([0, 1], p=[0.3, 0.7]),
            'transaction_frequency_1h': np.random.randint(0, 3),
            'transaction_frequency_24h': np.random.randint(1, 8),
            'avg_transaction_amount_30d': round(np.random.uniform(500, 3000), 2),
            'distance_from_usual_location_km': round(np.random.uniform(0, 50), 2),
            'time_since_last_transaction_min': round(np.random.uniform(1, 60), 2),
            'is_international': 0,
            'beneficiary_is_new': 1,
            'session_duration_sec': np.random.randint(5, 30),
            'failed_attempts_24h': np.random.randint(0, 3),
        })
    
    elif fraud_type == 'unusual_time':
        base_txn.update({
            'timestamp': _random_timestamp(random.choice([1, 2, 3, 4])),
            'amount': round(np.random.uniform(5000, 50000), 2),
            'device_type': random.choice(['android', 'ios']),
            'device_fingerprint': f"DEV_{random.randint(10000, 99999):05d}",
            'city': random.choice(cities),
            'is_new_device': np.random.choice([0, 1], p=[0.4, 0.6]),
            'transaction_frequency_1h': np.random.randint(1, 5),
            'transaction_frequency_24h': np.random.randint(3, 20),
            'avg_transaction_amount_30d': round(np.random.uniform(300, 2000), 2),
            'distance_from_usual_location_km': round(np.random.uniform(10, 200), 2),
            'time_since_last_transaction_min': round(np.random.uniform(0.5, 10), 2),
            'is_international': 0,
            'beneficiary_is_new': 1,
            'session_duration_sec': np.random.randint(3, 20),
            'failed_attempts_24h': np.random.randint(1, 5),
        })
    
    elif fraud_type == 'new_device':
        base_txn.update({
            'timestamp': _random_timestamp(random.randint(0, 23)),
            'amount': round(np.random.uniform(10000, 100000), 2),
            'device_type': random.choice(['android', 'ios']),
            'device_fingerprint': f"NEW_{random.randint(10000, 99999):05d}",
            'city': random.choice(cities[5:]),  # Unusual city
            'is_new_device': 1,
            'transaction_frequency_1h': np.random.randint(2, 8),
            'transaction_frequency_24h': np.random.randint(5, 25),
            'avg_transaction_amount_30d': round(np.random.uniform(200, 1500), 2),
            'distance_from_usual_location_km': round(np.random.uniform(100, 1000), 2),
            'time_since_last_transaction_min': round(np.random.uniform(0.1, 5), 2),
            'is_international': np.random.choice([0, 1], p=[0.7, 0.3]),
            'beneficiary_is_new': 1,
            'session_duration_sec': np.random.randint(3, 15),
            'failed_attempts_24h': np.random.randint(2, 6),
        })
    
    elif fraud_type == 'rapid_fire':
        base_txn.update({
            'timestamp': _random_timestamp(random.randint(0, 23)),
            'amount': round(np.random.uniform(1000, 20000), 2),
            'device_type': random.choice(['android', 'ios']),
            'device_fingerprint': f"DEV_{random.randint(10000, 99999):05d}",
            'city': random.choice(cities),
            'is_new_device': np.random.choice([0, 1], p=[0.5, 0.5]),
            'transaction_frequency_1h': np.random.randint(8, 20),
            'transaction_frequency_24h': np.random.randint(20, 50),
            'avg_transaction_amount_30d': round(np.random.uniform(300, 2000), 2),
            'distance_from_usual_location_km': round(np.random.uniform(0, 30), 2),
            'time_since_last_transaction_min': round(np.random.uniform(0.1, 2), 2),
            'is_international': 0,
            'beneficiary_is_new': np.random.choice([0, 1], p=[0.3, 0.7]),
            'session_duration_sec': np.random.randint(2, 10),
            'failed_attempts_24h': np.random.randint(3, 10),
        })
    
    else:  # geo_anomaly
        base_txn.update({
            'timestamp': _random_timestamp(random.randint(0, 23)),
            'amount': round(np.random.uniform(5000, 80000), 2),
            'device_type': random.choice(['android', 'ios']),
            'device_fingerprint': f"DEV_{random.randint(10000, 99999):05d}",
            'city': random.choice(cities[5:]),
            'is_new_device': np.random.choice([0, 1], p=[0.4, 0.6]),
            'transaction_frequency_1h': np.random.randint(1, 5),
            'transaction_frequency_24h': np.random.randint(3, 15),
            'avg_transaction_amount_30d': round(np.random.uniform(300, 2000), 2),
            'distance_from_usual_location_km': round(np.random.uniform(500, 2000), 2),
            'time_since_last_transaction_min': round(np.random.uniform(1, 30), 2),
            'is_international': np.random.choice([0, 1], p=[0.5, 0.5]),
            'beneficiary_is_new': 1,
            'session_duration_sec': np.random.randint(5, 30),
            'failed_attempts_24h': np.random.randint(0, 3),
        })
    
    return base_txn


if __name__ == "__main__":
    df = generate_synthetic_data(n_transactions=50000, fraud_ratio=0.03)

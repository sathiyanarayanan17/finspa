"""
FastAPI Backend - UPI Fraud Detection API
Real-time fraud scoring endpoint with dashboard APIs.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import time
import random
import numpy as np
from datetime import datetime

from app.models import (
    TransactionRequest, FraudDecision, DashboardStats,
    HealthResponse, RiskLevel
)
from app.fraud_engine import FraudDetectionEngine
from app.database import db


# Global state
engine: FraudDetectionEngine = None
start_time: float = 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize fraud detection engine on startup."""
    global engine, start_time
    start_time = time.time()
    engine = FraudDetectionEngine()
    print("🛡️ Fraud Detection Engine initialized")
    
    # Seed with sample transactions for demo
    _seed_demo_data()
    
    yield
    print("Shutting down Fraud Detection Engine")


app = FastAPI(
    title="UPI Fraud Detection API",
    description="AI-Powered Real-Time Fraud Detection for UPI Transactions",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        model_loaded=engine is not None,
        version="1.0.0",
        uptime_seconds=round(time.time() - start_time, 2)
    )


@app.post("/api/v1/analyze", response_model=FraudDecision)
async def analyze_transaction(txn: TransactionRequest):
    """
    Analyze a UPI transaction for fraud in real-time.
    Returns risk score, decision (APPROVE/BLOCK/CHALLENGE), and explanations.
    """
    if engine is None:
        raise HTTPException(status_code=503, detail="Engine not initialized")
    
    # Prepare features from request
    features = {
        'amount': txn.amount,
        'merchant_category': txn.merchant_category,
        'device_type': txn.device_type,
        'device_fingerprint': txn.device_fingerprint,
        'city': txn.city,
        'upi_app': txn.upi_app,
        'is_new_device': int(txn.is_new_device),
        'beneficiary_is_new': int(txn.beneficiary_is_new),
        'is_international': int(txn.is_international),
        'hour': datetime.now().hour,
        'day_of_week': datetime.now().weekday(),
        'is_weekend': int(datetime.now().weekday() >= 5),
        # Simulated user history (in production, fetched from user profile DB)
        'transaction_frequency_1h': random.randint(0, 5),
        'transaction_frequency_24h': random.randint(1, 15),
        'avg_transaction_amount_30d': random.uniform(500, 5000),
        'distance_from_usual_location_km': random.uniform(0, 50),
        'time_since_last_transaction_min': random.uniform(5, 200),
        'session_duration_sec': random.randint(10, 300),
        'failed_attempts_24h': random.randint(0, 2),
    }
    
    # Run through fraud detection engine
    result = engine.analyze_transaction(features)
    
    # Store in database
    db.store_transaction({
        'transaction_id': txn.transaction_id,
        'user_id': txn.user_id,
        'amount': txn.amount,
        'merchant_category': txn.merchant_category,
        'city': txn.city,
        'risk_score': result['risk_score'],
        'risk_level': result['risk_level'].value,
        'decision': result['decision'],
        'is_blocked': result['is_blocked'],
        'processing_time_ms': result['processing_time_ms'],
        'hour': features['hour'],
        'timestamp': datetime.now().isoformat()
    })
    
    return FraudDecision(
        transaction_id=txn.transaction_id,
        risk_score=result['risk_score'],
        risk_level=result['risk_level'],
        is_blocked=result['is_blocked'],
        decision=result['decision'],
        processing_time_ms=result['processing_time_ms'],
        explanations=result['explanations'],
        timestamp=datetime.now().isoformat()
    )


@app.get("/api/v1/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard summary statistics."""
    return db.get_stats()


@app.get("/api/v1/dashboard/transactions")
async def get_recent_transactions(limit: int = 50):
    """Get recent transaction history with fraud analysis."""
    return db.get_recent_transactions(limit)


@app.get("/api/v1/dashboard/risk-distribution")
async def get_risk_distribution():
    """Get risk score distribution for visualization."""
    return db.get_risk_distribution()


@app.get("/api/v1/dashboard/hourly-stats")
async def get_hourly_stats():
    """Get hourly transaction statistics."""
    return db.get_hourly_stats()


@app.post("/api/v1/simulate")
async def simulate_transactions(count: int = 10):
    """Simulate random transactions for demo purposes."""
    results = []
    
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata',
              'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
    categories = ['grocery', 'fuel', 'restaurant', 'online_shopping',
                  'utility_bill', 'entertainment', 'travel', 'transfer_p2p']
    apps = ['GooglePay', 'PhonePe', 'Paytm', 'BHIM', 'AmazonPay']
    
    for i in range(min(count, 100)):
        # 5% chance of generating a suspicious transaction
        is_suspicious = random.random() < 0.05
        
        if is_suspicious:
            amount = random.uniform(50000, 200000)
            is_new_device = True
            beneficiary_is_new = True
        else:
            amount = random.uniform(50, 10000)
            is_new_device = random.random() < 0.1
            beneficiary_is_new = random.random() < 0.15
        
        txn = TransactionRequest(
            transaction_id=f"SIM_{int(time.time()*1000)}_{i:04d}",
            user_id=f"USER_{random.randint(1, 5000):05d}",
            amount=round(amount, 2),
            merchant_category=random.choice(categories),
            device_type=random.choice(['android', 'ios']),
            device_fingerprint=f"DEV_{random.randint(1000, 9999)}",
            city=random.choice(cities),
            upi_app=random.choice(apps),
            is_new_device=is_new_device,
            beneficiary_is_new=beneficiary_is_new,
            is_international=random.random() < 0.02
        )
        
        result = await analyze_transaction(txn)
        results.append({
            'transaction_id': result.transaction_id,
            'amount': txn.amount,
            'risk_score': result.risk_score,
            'decision': result.decision
        })
    
    return {
        'simulated': len(results),
        'blocked': sum(1 for r in results if r['decision'] == 'BLOCK'),
        'challenged': sum(1 for r in results if r['decision'] == 'CHALLENGE'),
        'approved': sum(1 for r in results if r['decision'] == 'APPROVE'),
        'transactions': results
    }


def _seed_demo_data():
    """Seed database with sample transactions for demo."""
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata']
    categories = ['grocery', 'fuel', 'restaurant', 'online_shopping', 'utility_bill']
    
    for i in range(100):
        is_fraud = random.random() < 0.04
        
        if is_fraud:
            amount = random.uniform(50000, 150000)
            risk_score = random.uniform(0.7, 0.95)
            decision = "BLOCK"
            is_blocked = True
        else:
            amount = random.uniform(50, 8000)
            risk_score = random.uniform(0.01, 0.3)
            decision = "APPROVE"
            is_blocked = False
        
        db.store_transaction({
            'transaction_id': f"SEED_{i:06d}",
            'user_id': f"USER_{random.randint(1, 5000):05d}",
            'amount': round(amount, 2),
            'merchant_category': random.choice(categories),
            'city': random.choice(cities),
            'risk_score': round(risk_score, 4),
            'risk_level': 'critical' if risk_score > 0.8 else 'high' if risk_score > 0.6 else 'medium' if risk_score > 0.35 else 'low',
            'decision': decision,
            'is_blocked': is_blocked,
            'processing_time_ms': round(random.uniform(15, 85), 2),
            'hour': random.randint(6, 23),
            'timestamp': datetime.now().isoformat()
        })
    
    print(f"Seeded {100} demo transactions")

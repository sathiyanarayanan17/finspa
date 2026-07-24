"""
Fraud Detection Model Training Pipeline
Trains XGBoost + Isolation Forest ensemble for UPI fraud detection.
Includes SHAP explainability.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    precision_recall_curve, f1_score
)
from sklearn.ensemble import IsolationForest
import xgboost as xgb
import joblib
import json
import os

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("SHAP not installed. Explainability features will be limited.")


def load_and_preprocess(data_path='../data/upi_transactions.csv'):
    """Load and preprocess the transaction dataset."""
    print("Loading dataset...")
    df = pd.read_csv(data_path)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Fraud ratio: {df['is_fraud'].mean()*100:.2f}%")
    
    # Feature engineering
    df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
    df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_night'] = ((df['hour'] >= 23) | (df['hour'] <= 5)).astype(int)
    
    # Amount relative to user average
    df['amount_ratio'] = df['amount'] / (df['avg_transaction_amount_30d'] + 1)
    
    # Velocity score
    df['velocity_score'] = df['transaction_frequency_1h'] / (df['time_since_last_transaction_min'] + 1)
    
    # Risk indicators
    df['risk_indicators'] = (
        df['is_new_device'] + 
        df['beneficiary_is_new'] + 
        df['is_night'] + 
        (df['failed_attempts_24h'] > 2).astype(int) +
        (df['distance_from_usual_location_km'] > 100).astype(int)
    )
    
    return df


def prepare_features(df):
    """Prepare features for model training."""
    
    # Encode categorical features
    categorical_cols = ['merchant_category', 'device_type', 'city', 'upi_app']
    label_encoders = {}
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[col + '_encoded'] = le.fit_transform(df[col].astype(str))
        label_encoders[col] = le
    
    # Select features for model
    feature_cols = [
        'amount', 'is_new_device', 'transaction_frequency_1h',
        'transaction_frequency_24h', 'avg_transaction_amount_30d',
        'distance_from_usual_location_km', 'time_since_last_transaction_min',
        'is_international', 'beneficiary_is_new', 'session_duration_sec',
        'failed_attempts_24h', 'hour', 'day_of_week', 'is_weekend',
        'is_night', 'amount_ratio', 'velocity_score', 'risk_indicators',
        'merchant_category_encoded', 'device_type_encoded',
        'city_encoded', 'upi_app_encoded'
    ]
    
    X = df[feature_cols]
    y = df['is_fraud']
    
    return X, y, feature_cols, label_encoders


def train_xgboost(X_train, y_train, X_test, y_test):
    """Train XGBoost classifier with optimized hyperparameters."""
    print("\n" + "="*50)
    print("Training XGBoost Model...")
    print("="*50)
    
    # Calculate scale_pos_weight for imbalanced dataset
    scale_pos_weight = len(y_train[y_train == 0]) / len(y_train[y_train == 1])
    
    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=scale_pos_weight,
        min_child_weight=3,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=1.0,
        random_state=42,
        eval_metric='aucpr',
        use_label_encoder=False
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )
    
    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    print("\nXGBoost Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
    print(f"ROC-AUC Score: {roc_auc_score(y_test, y_prob):.4f}")
    
    return model, y_prob


def train_isolation_forest(X_train):
    """Train Isolation Forest for anomaly detection (Layer 3)."""
    print("\n" + "="*50)
    print("Training Isolation Forest (Anomaly Detection)...")
    print("="*50)
    
    iso_forest = IsolationForest(
        n_estimators=100,
        contamination=0.03,
        random_state=42,
        n_jobs=-1
    )
    
    iso_forest.fit(X_train)
    print("Isolation Forest trained successfully.")
    
    return iso_forest


def generate_shap_explanations(model, X_test, feature_cols):
    """Generate SHAP values for model explainability."""
    if not SHAP_AVAILABLE:
        print("SHAP not available. Skipping explainability analysis.")
        return None
    
    print("\n" + "="*50)
    print("Generating SHAP Explanations...")
    print("="*50)
    
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test[:100])
    
    # Feature importance from SHAP
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': np.abs(shap_values).mean(axis=0)
    }).sort_values('importance', ascending=False)
    
    print("\nTop 10 Most Important Features (SHAP):")
    print(feature_importance.head(10).to_string(index=False))
    
    return feature_importance


def save_models(xgb_model, iso_forest, scaler, label_encoders, feature_cols, metrics):
    """Save trained models and artifacts."""
    os.makedirs('../backend/app/models', exist_ok=True)
    
    # Save XGBoost model
    joblib.dump(xgb_model, '../backend/app/models/xgboost_fraud_model.joblib')
    
    # Save Isolation Forest
    joblib.dump(iso_forest, '../backend/app/models/isolation_forest_model.joblib')
    
    # Save scaler
    joblib.dump(scaler, '../backend/app/models/scaler.joblib')
    
    # Save label encoders
    joblib.dump(label_encoders, '../backend/app/models/label_encoders.joblib')
    
    # Save feature columns
    with open('../backend/app/models/feature_cols.json', 'w') as f:
        json.dump(feature_cols, f)
    
    # Save metrics
    with open('../backend/app/models/metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print("\nAll models saved to ../backend/app/models/")


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("  UPI FRAUD DETECTION - MODEL TRAINING PIPELINE")
    print("=" * 60)
    
    # Load and preprocess
    df = load_and_preprocess()
    
    # Prepare features
    X, y, feature_cols, label_encoders = prepare_features(df)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=feature_cols)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTraining set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    print(f"Training fraud ratio: {y_train.mean()*100:.2f}%")
    
    # Train XGBoost (Layer 2)
    xgb_model, y_prob = train_xgboost(X_train, y_train, X_test, y_test)
    
    # Train Isolation Forest (Layer 3)
    iso_forest = train_isolation_forest(X_train)
    
    # Anomaly scores on test set
    anomaly_scores = iso_forest.decision_function(X_test)
    anomaly_preds = iso_forest.predict(X_test)
    anomaly_preds = (anomaly_preds == -1).astype(int)
    
    print(f"\nIsolation Forest detected {anomaly_preds.sum()} anomalies in test set")
    
    # Combined ensemble score
    ensemble_score = 0.7 * y_prob + 0.3 * (1 - (anomaly_scores - anomaly_scores.min()) / 
                                             (anomaly_scores.max() - anomaly_scores.min()))
    ensemble_pred = (ensemble_score > 0.5).astype(int)
    
    print("\n" + "="*50)
    print("ENSEMBLE MODEL (XGBoost + Isolation Forest)")
    print("="*50)
    print(classification_report(y_test, ensemble_pred, target_names=['Legitimate', 'Fraud']))
    
    # Metrics
    metrics = {
        'accuracy': float((ensemble_pred == y_test).mean()),
        'roc_auc': float(roc_auc_score(y_test, ensemble_score)),
        'f1_score': float(f1_score(y_test, ensemble_pred)),
        'total_transactions_tested': int(len(y_test)),
        'fraud_detected': int(ensemble_pred.sum()),
        'actual_fraud': int(y_test.sum())
    }
    
    print(f"\nFinal Metrics:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    
    # SHAP Explainability
    generate_shap_explanations(xgb_model, X_test, feature_cols)
    
    # Save everything
    save_models(xgb_model, iso_forest, scaler, label_encoders, feature_cols, metrics)
    
    print("\n" + "="*60)
    print("  TRAINING COMPLETE!")
    print("="*60)


if __name__ == "__main__":
    main()

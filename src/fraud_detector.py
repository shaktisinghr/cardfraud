# src/fraud_detector.py

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FraudDetector:
    """
    Detects fraudulent transactions using rule-based and ML-based approaches.
    
    Features:
    - Rule-based detection: Flags transactions with amount > $3000
    - ML-based detection: Uses IsolationForest to detect anomalies
    - Provides reason for each fraud decision
    """
    
    def __init__(self):
        """Initialize the fraud detector."""
        self.model = None
        self.is_trained = False
    
    def train(self, initial_data):
        """
        Train the IsolationForest model on initial transaction data.
        
        Args:
            initial_data (list): List of transaction dictionaries with at least
                               'amount' and 'terminal_id' fields
        
        Raises:
            ValueError: If initial_data is empty or invalid
        """
        if not initial_data or len(initial_data) == 0:
            raise ValueError("initial_data must not be empty")
        
        # Extract features from transaction data
        features = []
        for transaction in initial_data:
            if not isinstance(transaction, dict):
                raise ValueError("Each transaction must be a dictionary")
            if 'amount' not in transaction or 'terminal_id' not in transaction:
                raise ValueError("Each transaction must have 'amount' and 'terminal_id' fields")
            
            features.append([transaction['amount'], transaction['terminal_id']])
        
        features = np.array(features)
        
        # Initialize and train the model
        self.model = IsolationForest(
            contamination=0.05,
            random_state=42,
            n_estimators=100
        )
        self.model.fit(features)
        self.is_trained = True
        logger.info(f"FraudDetector trained on {len(initial_data)} transactions")
    
    def check(self, transaction):
        """
        Check if a transaction is fraudulent.
        
        Args:
            transaction (dict): Transaction dictionary with 'amount' and 'terminal_id'
        
        Returns:
            tuple: (is_fraud: bool, reason: str)
                - (True, "Rule: High Value") if amount > 3000
                - (True, "AI: Anomaly Detected") if model detects anomaly (-1)
                - (False, "Clean") otherwise
        
        Raises:
            ValueError: If transaction is invalid or model is not trained
            RuntimeError: If model is not trained
        """
        if not self.is_trained:
            raise RuntimeError("Model must be trained before checking transactions. Call train() first.")
        
        if not isinstance(transaction, dict):
            raise ValueError("Transaction must be a dictionary")
        
        if 'amount' not in transaction or 'terminal_id' not in transaction:
            raise ValueError("Transaction must have 'amount' and 'terminal_id' fields")
        
        amount = transaction['amount']
        terminal_id = transaction['terminal_id']
        
        # Rule-based detection: High value transactions
        if amount > 3000:
            return (True, "Rule: High Value")
        
        # ML-based detection: Anomaly detection
        features = np.array([[amount, terminal_id]])
        prediction = self.model.predict(features)[0]
        
        if prediction == -1:  # -1 indicates anomaly, 1 indicates normal
            return (True, "AI: Anomaly Detected")
        
        # No fraud detected
        return (False, "Clean")


def load_data(filename):
    """Load transaction data from CSV file."""
    try:
        return pd.read_csv(filename)
    except FileNotFoundError:
        logger.error(f"File {filename} not found")
        raise
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        raise


def preprocess_data(df):
    """Preprocess transaction data for analysis."""
    if 'Timestamp' in df.columns:
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    return df


def analyze_transactions_batch(transactions_data, detector):
    """
    Analyze a batch of transactions using the trained detector.
    
    Args:
        transactions_data (list): List of transaction dictionaries
        detector (FraudDetector): Trained fraud detector
    
    Returns:
        list: List of dictionaries with fraud check results
    """
    results = []
    for transaction in transactions_data:
        try:
            is_fraud, reason = detector.check(transaction)
            results.append({
                'id': transaction.get('id'),
                'amount': transaction.get('amount'),
                'terminal_id': transaction.get('terminal_id'),
                'is_fraud': is_fraud,
                'reason': reason
            })
        except Exception as e:
            logger.warning(f"Error checking transaction {transaction.get('id')}: {e}")
            continue
    
    return results


if __name__ == "__main__":
    # Example usage
    from data_generator import generate_transactions
    
    # Generate sample transactions
    transactions = generate_transactions(100, seed=42)
    
    # Initialize and train detector
    detector = FraudDetector()
    detector.train(transactions[:80])  # Train on first 80
    
    # Check remaining transactions
    test_transactions = transactions[80:]
    results = analyze_transactions_batch(test_transactions, detector)
    
    # Print results
    fraud_count = sum(1 for r in results if r['is_fraud'])
    print(f"Analyzed {len(results)} transactions")
    print(f"Flagged {fraud_count} as fraudulent")
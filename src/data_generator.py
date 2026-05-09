# src/data_generator.py

import csv
from faker import Faker
import random
from datetime import datetime, timedelta
from collections import defaultdict
import uuid

fake = Faker()


class TransactionGenerator:
    """
    Generates synthetic transaction data with realistic patterns and fraud injection.
    
    Features:
    - Generates individual transactions with masked card numbers
    - Injects fraud patterns with 5% probability
    - Tracks duplicate card usage within 1-second windows
    """
    
    def __init__(self, seed=None):
        """Initialize the generator with optional seed for reproducibility."""
        if seed is not None:
            random.seed(seed)
            Faker.seed(seed)
        self.recent_transactions = defaultdict(list)  # card_mask -> [(timestamp, amount)]
        self.current_time = datetime.now()
    
    def generate_one(self):
        """
        Generate a single transaction.
        
        Returns:
            dict: Transaction with id, card_mask, amount, terminal_id, timestamp
        """
        # Generate base transaction data
        transaction_id = str(uuid.uuid4())
        self.current_time += timedelta(milliseconds=random.randint(10, 1000))
        timestamp = self.current_time
        
        card_number = fake.credit_card_number(card_type='visa')
        card_mask = f"{card_number[:6]}****{card_number[-4:]}"
        
        terminal_id = random.randint(1, 100)
        amount = round(random.uniform(5, 5000), 2)
        
        # Apply fraud pattern injection (5% chance)
        is_fraud = False
        if random.random() < 0.05:
            # Condition 1: Amount > $3000
            if random.random() < 0.5:
                amount = round(random.uniform(3001, 5000), 2)
                is_fraud = True
            else:
                # Condition 2: Same card used twice in 1 second
                # Check if this card was used in the last 1 second
                if card_mask in self.recent_transactions:
                    recent = [ts for ts, amt in self.recent_transactions[card_mask] 
                             if (timestamp - ts).total_seconds() <= 1.0]
                    if recent:
                        is_fraud = True
        
        # Track this transaction for duplicate detection
        self.recent_transactions[card_mask].append((timestamp, amount))
        
        # Clean up old transactions (older than 2 seconds) to prevent memory leak
        cutoff_time = timestamp - timedelta(seconds=2)
        for card in self.recent_transactions:
            self.recent_transactions[card] = [
                (ts, amt) for ts, amt in self.recent_transactions[card]
                if ts > cutoff_time
            ]
        
        return {
            "id": transaction_id,
            "card_mask": card_mask,
            "amount": amount,
            "terminal_id": terminal_id,
            "timestamp": timestamp.isoformat(),
            "_is_fraud_injected": is_fraud  # Internal flag for validation
        }


def generate_transactions(num_transactions, seed=None):
    """
    Generate multiple transactions.
    
    Args:
        num_transactions (int): Number of transactions to generate
        seed (int, optional): Random seed for reproducibility
    
    Returns:
        list: List of transaction dictionaries
    """
    generator = TransactionGenerator(seed=seed)
    transactions = []
    for _ in range(num_transactions):
        transactions.append(generator.generate_one())
    return transactions


def save_to_csv(transactions, filename):
    """Save transactions to CSV file."""
    if not transactions:
        return
    
    # Use keys from first transaction (excluding internal flags)
    fieldnames = [k for k in transactions[0].keys() if not k.startswith('_')]
    
    with open(filename, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for transaction in transactions:
            row = {k: v for k, v in transaction.items() if not k.startswith('_')}
            writer.writerow(row)


if __name__ == "__main__":
    num_transactions = 100
    transactions = generate_transactions(num_transactions, seed=42)
    save_to_csv(transactions, "transactions.csv")
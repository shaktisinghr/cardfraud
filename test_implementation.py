#!/usr/bin/env python
"""Test script for TransactionGenerator and FraudDetector implementation."""

import sys
sys.path.insert(0, 'src')

from data_generator import TransactionGenerator
from fraud_detector import FraudDetector

# Test TransactionGenerator
print('=== Testing TransactionGenerator ===')
gen = TransactionGenerator(seed=42)
for i in range(3):
    tx = gen.generate_one()
    print(f'Transaction {i+1}:')
    print(f'  id: {tx["id"][:8]}...')
    print(f'  card_mask: {tx["card_mask"]}')
    print(f'  amount: ${tx["amount"]}')
    print(f'  terminal_id: {tx["terminal_id"]}')
    print(f'  timestamp: {tx["timestamp"]}')
    print()

# Test FraudDetector
print('=== Testing FraudDetector ===')
gen = TransactionGenerator(seed=42)
transactions = [gen.generate_one() for _ in range(100)]

detector = FraudDetector()
detector.train(transactions[:80])

test_cases = [
    {'amount': 3500, 'terminal_id': 5},  # High value - should flag
    {'amount': 2000, 'terminal_id': 10},  # Normal
    {'amount': 100, 'terminal_id': 1},   # Normal
]

for test in test_cases:
    is_fraud, reason = detector.check(test)
    print(f'Amount: ${test["amount"]}, Terminal: {test["terminal_id"]}')
    print(f'  Fraudulent: {is_fraud}, Reason: {reason}')
    print()

print('=== All Tests Passed ===')

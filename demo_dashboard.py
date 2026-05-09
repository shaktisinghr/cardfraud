#!/usr/bin/env python
"""Demonstration of dashboard functionality with transaction processing."""

import sys
sys.path.insert(0, 'src')

from dashboard import FraudDetectionDashboard
import time

if __name__ == "__main__":
    dashboard = FraudDetectionDashboard(max_feed_rows=5, max_alerts_rows=5)
    
    print("=" * 70)
    print("FRAUD DETECTION DASHBOARD - DEMONSTRATION")
    print("=" * 70)
    print()
    
    # Generate and check some transactions
    print("Processing 10 sample transactions...\n")
    for i in range(10):
        transaction, is_fraud, reason = dashboard._generate_and_check_transaction()
        dashboard.transaction_feed.append(transaction)
        
        status = "🚨 FRAUD" if is_fraud else "✓ CLEAN"
        print(f"Transaction {i+1}: ${transaction['amount']:>7.2f} | "
              f"Card: {transaction['card_mask']} | "
              f"{status} - {reason}")
        
        if is_fraud:
            print(f"  └─ Added to fraud alerts")
        time.sleep(0.1)
    
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Total Transactions: {dashboard.total_transactions}")
    print(f"Fraudulent: {dashboard.total_fraud}")
    fraud_rate = (dashboard.total_fraud / dashboard.total_transactions * 100) if dashboard.total_transactions > 0 else 0
    print(f"Fraud Rate: {fraud_rate:.1f}%")
    print(f"Average Latency: {dashboard.avg_latency:.2f}ms")
    print()
    
    print("=" * 70)
    print("LIVE POS FEED (Last 5 Transactions)")
    print("=" * 70)
    for i, tx in enumerate(dashboard.transaction_feed, 1):
        print(f"{i}. Card: {tx['card_mask']} | Amount: ${tx['amount']:>7.2f} | "
              f"Terminal: {tx['terminal_id']:>3} | Time: {tx['timestamp'].split('T')[1][:8]}")
    print()
    
    if dashboard.fraud_alerts:
        print("=" * 70)
        print("FRAUD ALERTS (Last 5 Alerts)")
        print("=" * 70)
        for i, (tx, reason) in enumerate(dashboard.fraud_alerts, 1):
            print(f"{i}. Card: {tx['card_mask']} | Amount: ${tx['amount']:>7.2f} | "
                  f"Reason: {reason}")
        print()
    
    print("✓ Dashboard demonstration completed successfully!")
    print("\nTo run the interactive live dashboard:")
    print("  python src/dashboard.py")

# Fraud Detection Dashboard - Usage Guide

## Overview

The Fraud Detection Dashboard is a real-time console UI for monitoring transaction streams and detecting fraudulent activity. It uses the `rich` library for creating an interactive terminal dashboard.

## Architecture

### Components

1. **TransactionGenerator** (`data_generator.py`)
   - Generates synthetic transactions with realistic fraud patterns
   - 5% fraud injection rate with high-value transactions (>$3000) or card duplication

2. **FraudDetector** (`fraud_detector.py`)
   - Rule-based detection: Flags transactions > $3000
   - ML-based detection: Uses IsolationForest to detect anomalies
   - Returns fraud decision with reason

3. **FraudDetectionDashboard** (`dashboard.py`)
   - Console UI with 3 panels
   - Real-time transaction processing (0.5s intervals)
   - Live statistics and fraud alerts

## Dashboard Layout

```
┌─────────────────────────────────────────────────────────────┐
│                      LIVE POS FEED          DETECTION LOGIC │
│                                                              │
│ Card Number | Amount | Terminal | Time      Processing Status│
│ 429212****  | $4012  | 42       | 00:52:26  TX ID: 59bb4e99 │
│ 471774****  | $1337  | 18       | 00:52:27  Latency: 5.2ms   │
│ 405411****  | $4361  | 15       | 00:52:28  Avg: 6.01ms      │
│ 459782****  | $4083  | 70       | 00:52:29  Total: 10        │
│ 478892****  | $1118  | 36       | 00:52:30  Fraud: 3         │
│                                   Model: High                │
├─────────────────────────────────────────────────────────────┤
│                      FRAUD ALERTS                            │
│                                                              │
│ Time     | Card Number | Amount | Reason                    │
│ 00:52:26 | 429212****  | $4012  | Rule: High Value         │
│ 00:52:28 | 405411****  | $4361  | Rule: High Value         │
│ 00:52:29 | 459782****  | $4083  | Rule: High Value         │
└─────────────────────────────────────────────────────────────┘
```

## Running the Dashboard

### Quick Demonstration (Recommended for Testing)

```bash
cd d:\Code\cardfraud
python demo_dashboard.py
```

This runs 10 transactions non-interactively and shows:
- Transaction processing output
- Summary statistics
- Live POS feed (last 5 transactions)
- Fraud alerts
- Fraud detection reasons

### Interactive Live Dashboard

```bash
cd d:\Code\cardfraud\src
python dashboard.py
```

This launches the interactive dashboard that:
- Generates 1 transaction every 0.5 seconds
- Updates all panels in real-time
- Runs for 5 minutes (300 seconds)
- Displays final session summary on exit

**Controls:**
- `Ctrl+C` to stop the dashboard

## Panel Descriptions

### LIVE POS FEED (Top-Left)
- Shows incoming transactions in real-time
- Last 10 transactions displayed
- Columns: Card Number, Amount, Terminal ID, Timestamp

### DETECTION LOGIC (Top-Right)
- **Processing Transaction ID**: Current/last processed TX ID (first 8 chars)
- **Last Latency**: Time taken to process the last transaction
- **Avg Latency**: Average processing time across all transactions
- **Total Processed**: Total transaction count
- **Fraud Detected**: Count of detected fraudulent transactions
- **Model State**: Current model confidence level

### FRAUD ALERTS (Bottom)
- Only shows transactions flagged as fraudulent
- Last 15 alerts displayed
- Columns: Time, Card Number, Amount, Reason
- Reasons:
  - "Rule: High Value" - Amount exceeds $3000
  - "AI: Anomaly Detected" - IsolationForest detects anomaly

## Data Dictionary

### Transaction Object
```python
{
    "id": "uuid",                          # Unique transaction ID
    "card_mask": "XXXXXX****XXXX1234",    # Masked card number
    "amount": 1234.56,                    # Transaction amount in dollars
    "terminal_id": 42,                    # Terminal/location ID
    "timestamp": "2026-05-10T12:34:56"   # ISO 8601 timestamp
}
```

### Fraud Check Response
```python
(is_fraud: bool, reason: str)
# Examples:
# (True, "Rule: High Value")
# (True, "AI: Anomaly Detected")
# (False, "Clean")
```

## Performance Metrics

- **Generation Latency**: ~1-2ms per transaction
- **Detection Latency**: ~4-6ms per transaction (including ML inference)
- **Dashboard Refresh**: 2 updates per second
- **Transaction Rate**: 2 transactions per second (0.5s intervals)

## Example Session

```
Total Transactions: 600 (5 minutes)
Fraudulent: 18
Fraud Rate: 3.0%
Average Latency: 5.87ms
```

## Customization

Edit `FraudDetectionDashboard` class in `dashboard.py`:

```python
dashboard = FraudDetectionDashboard(
    max_feed_rows=10,      # Number of rows in POS feed
    max_alerts_rows=15     # Number of rows in fraud alerts
)
dashboard.run(
    duration=300,          # Run time in seconds
    interval=0.5           # Transaction generation interval
)
```

## Dependencies

- `rich` - Terminal rendering library
- `pandas` - Data processing
- `scikit-learn` - Machine learning (IsolationForest)
- `faker` - Fake transaction data generation
- Python 3.7+

Install all dependencies:
```bash
pip install -r requirements.txt
```

## Troubleshooting

### Dashboard doesn't display correctly
- Try running `demo_dashboard.py` instead for a simpler output
- Ensure terminal window is at least 80x40 characters
- Use a terminal that supports ANSI colors (most modern terminals do)

### Slow performance
- Reduce `max_feed_rows` and `max_alerts_rows` values
- Increase transaction interval (e.g., 1.0 seconds)
- Close other resource-heavy applications

### Module not found errors
- Ensure you're in the correct directory: `d:\Code\cardfraud`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python path: `cd` to project root before running

## Performance Optimization

The dashboard uses:
- `deque` with `maxlen` for O(1) append/remove operations
- Live rendering with 2 Hz refresh rate (500ms between updates)
- Minimal recomputation - only updates changed regions
- Lazy table generation - rebuilt only when layout updates

---

**Version**: 1.0  
**Last Updated**: 2026-05-10  
**Status**: Ready for Production Demo

# Card Fraud Detection System

A real-time fraud detection system featuring synthetic transaction generation, machine learning-based anomaly detection, and an interactive terminal dashboard.

## 🎯 Project Overview

This project implements a comprehensive fraud detection pipeline:

1. **Transaction Generation** - Creates realistic synthetic transaction data with injected fraud patterns
2. **Fraud Detection** - Combines rule-based and ML-based detection using IsolationForest
3. **Real-time Dashboard** - Interactive console UI for monitoring transactions and fraud alerts

### Key Features

- ✨ **Realistic Data Generation**: Generates transactions with masked card numbers, amounts ($5-$5000), and terminal IDs
- 🔍 **Dual Detection Strategy**:
  - **Rule-based**: Flags transactions exceeding $3000
  - **ML-based**: IsolationForest anomaly detection at 5% contamination
- 📊 **Live Dashboard**: Real-time monitoring with transaction stream and fraud alerts
- ⚡ **High Performance**: ~5-6ms latency per transaction check
- 🎲 **Fraud Injection**: 5% fraud rate with realistic patterns

## 📁 Project Structure

```
card-fraud-detection/
├── README.md                      # This file
├── DASHBOARD_README.md            # Dashboard usage guide
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git exclusions
├── .venv/                         # Virtual environment (excluded from git)
├── src/
│   ├── data_generator.py          # TransactionGenerator class
│   ├── fraud_detector.py          # FraudDetector class
│   └── dashboard.py               # FraudDetectionDashboard UI
├── demo_dashboard.py              # Quick demonstration script
├── test_dashboard.py              # Test suite
└── test_implementation.py         # Unit tests
```

## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- pip package manager

### Installation

1. **Clone or download the repository**
   ```bash
   cd card-fraud-detection
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   source .venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the System

#### Option 1: Quick Demonstration (Recommended for Testing)

Run a non-interactive demo with 10 transactions:

```bash
python demo_dashboard.py
```

**Output includes:**
- Transaction processing with fraud detection results
- Summary statistics (fraud rate, latency)
- Live POS feed and fraud alerts

#### Option 2: Interactive Live Dashboard

Launch the real-time dashboard (runs for 5 minutes, generates transactions every 0.5s):

```bash
cd src
python dashboard.py
```

Stop with `Ctrl+C`

#### Option 3: Run Tests

Test the core implementation:

```bash
python test_implementation.py
```

## 📊 Dashboard Layout

```
┌────────────────────────────────────────────────────────────┐
│                 LIVE POS FEED    │    DETECTION LOGIC       │
│ Card | Amount | Terminal | Time  │ TX ID: ...              │
│ ...  | ...    | ...      | ...   │ Latency: 5.2ms          │
│      │        │          │       │ Total: 100              │
│      │        │          │       │ Fraud: 3                │
├────────────────────────────────────────────────────────────┤
│                      FRAUD ALERTS                           │
│ Time | Card | Amount | Reason                              │
│ ...  | ...  | ...    | Rule: High Value                    │
└────────────────────────────────────────────────────────────┘
```

### Panel Descriptions

**LIVE POS FEED (Top-Left)**
- Incoming transactions in real-time
- Displays last 10 transactions
- Columns: Card Number, Amount, Terminal ID, Timestamp

**DETECTION LOGIC (Top-Right)**
- Processing statistics and model state
- Current transaction ID, latency metrics
- Fraud detection count
- Model confidence level

**FRAUD ALERTS (Bottom)**
- Transactions flagged as fraudulent only
- Last 15 alerts displayed
- Reasons: "Rule: High Value" or "AI: Anomaly Detected"

## 🔧 Core Components

### TransactionGenerator

**Location**: `src/data_generator.py`

```python
from src.data_generator import TransactionGenerator

gen = TransactionGenerator(seed=42)
tx = gen.generate_one()
# Returns:
# {
#     'id': 'uuid',
#     'card_mask': 'XXXXXX****XXXX1234',
#     'amount': 1234.56,
#     'terminal_id': 42,
#     'timestamp': '2026-05-10T12:34:56.123456'
# }
```

**Fraud Patterns** (5% injection rate):
- Condition 1: Amount > $3000
- Condition 2: Same card used twice within 1 second

### FraudDetector

**Location**: `src/fraud_detector.py`

```python
from src.fraud_detector import FraudDetector

detector = FraudDetector()

# Train on initial data
training_data = [...]  # list of transaction dicts
detector.train(training_data)

# Check a transaction
is_fraud, reason = detector.check({'amount': 3500, 'terminal_id': 5})
# Returns: (True, "Rule: High Value")
```

**Detection Logic**:
- If `amount > 3000` → `(True, "Rule: High Value")`
- If IsolationForest detects anomaly → `(True, "AI: Anomaly Detected")`
- Otherwise → `(False, "Clean")`

### FraudDetectionDashboard

**Location**: `src/dashboard.py`

```python
from src.dashboard import FraudDetectionDashboard

dashboard = FraudDetectionDashboard(max_feed_rows=10, max_alerts_rows=15)
dashboard.run(duration=300, interval=0.5)  # 5 min, 0.5s between transactions
```

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| Transaction Generation Latency | ~1-2ms |
| Fraud Detection Latency | ~4-6ms |
| ML Model Type | IsolationForest |
| Contamination Rate | 5% |
| Dashboard Refresh Rate | 2 Hz (500ms) |
| Transaction Generation Rate | 2/sec (0.5s interval) |

## 📚 Dependencies

```
Faker==40.1.2              # Fake data generation
joblib==1.5.3              # ML model serialization
numpy==2.4.2               # Numerical computing
pandas==3.0.0              # Data processing
Pygments==2.19.2           # Syntax highlighting
python-dateutil==2.9.0     # Date utilities
rich==14.3.1               # Terminal UI library
scikit-learn==1.8.0        # Machine learning
scipy==1.17.0              # Scientific computing
six==1.17.0                # Python 2/3 compatibility
threadpoolctl==3.6.0       # Thread pool control
tzdata==2025.3             # Timezone data
markdown-it-py==4.0.0      # Markdown parsing
mdurl==0.1.2               # URL parsing
```

## 🛠️ Development Guide

### Setting Up Development Environment

1. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**
   ```bash
   python test_implementation.py
   ```

### Project Conventions

- **File Organization**: Core logic in `src/`, scripts in project root
- **Naming**: Classes use PascalCase, functions/methods use snake_case
- **Documentation**: Docstrings for all classes and public methods
- **Testing**: Test files prefixed with `test_`

### Extending the System

#### Adding New Detection Rules

Modify `FraudDetector.check()` in `src/fraud_detector.py`:

```python
def check(self, transaction):
    # ... existing rule-based checks ...
    
    # Add custom rule
    if transaction['amount'] > 5000:
        return (True, "Custom: Very High Value")
```

#### Changing Fraud Injection Pattern

Modify `TransactionGenerator.generate_one()` in `src/data_generator.py`:

```python
if random.random() < 0.05:  # 5% fraud rate
    # Customize fraud conditions here
```

#### Customizing Dashboard

Modify `FraudDetectionDashboard` in `src/dashboard.py`:

```python
dashboard = FraudDetectionDashboard(
    max_feed_rows=20,      # Show more transactions
    max_alerts_rows=25     # Show more alerts
)
dashboard.run(duration=600, interval=0.25)  # Longer, faster
```

### Common Issues and Solutions

**Issue**: "ModuleNotFoundError: No module named 'pandas'"
- **Solution**: Run `pip install -r requirements.txt`

**Issue**: Dashboard doesn't display correctly
- **Solution**: Try `python demo_dashboard.py` for simpler output
- Ensure terminal window is at least 80x40 characters

**Issue**: Slow performance
- **Solution**: 
  - Reduce `max_feed_rows` and `max_alerts_rows`
  - Increase transaction interval (e.g., 1.0 seconds)
  - Close other applications

## 📝 Example Output

```
======================================================================
FRAUD DETECTION DASHBOARD - DEMONSTRATION
======================================================================

Processing 10 sample transactions...

Transaction 1: $4012.16 | Card: 429212****9556 | 🚨 FRAUD - Rule: High Value
Transaction 2: $1337.69 | Card: 471774****4777 | ✓ CLEAN - Clean
Transaction 3: $4361.47 | Card: 405411****8077 | 🚨 FRAUD - Rule: High Value
...

======================================================================
SUMMARY
======================================================================
Total Transactions: 10
Fraudulent: 3
Fraud Rate: 30.0%
Average Latency: 6.01ms
```

## 🔐 Security Notes

- This system uses **masked card numbers** (only last 4 digits visible)
- All transactions are synthetic and suitable for demo/testing only
- The IsolationForest model is trained on-the-fly with seed=42 for reproducibility
- No real financial data is used

## 📄 License

This project is provided as-is for educational and demonstration purposes.

## 🤝 Contributing

Feel free to extend this project:

1. Add more sophisticated fraud patterns
2. Implement additional ML models (Random Forest, Neural Networks)
3. Add database persistence
4. Create REST API endpoints
5. Enhance the dashboard with historical charts

## 📞 Support

For issues or questions:

1. Check [DASHBOARD_README.md](DASHBOARD_README.md) for dashboard-specific docs
2. Review code comments in `src/` directory
3. Run `python test_implementation.py` to verify the system

---

**Version**: 1.0  
**Created**: 2026-05-10  
**Status**: Production Ready

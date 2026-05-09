#!/usr/bin/env python
"""Quick test of the dashboard with shorter duration."""

import sys
sys.path.insert(0, 'src')

from dashboard import FraudDetectionDashboard

if __name__ == "__main__":
    dashboard = FraudDetectionDashboard()
    # Run for 20 seconds with 0.5 second intervals
    print("Running dashboard for 20 seconds (generates 40 transactions)...")
    dashboard.run(duration=20, interval=0.5)

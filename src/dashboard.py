#!/usr/bin/env python
"""
Fraud Detection Dashboard - Console UI using Rich library.

Displays:
- Live POS Feed: Incoming transactions
- Detection Logic: Processing stats
- Fraud Alerts: Detected fraudulent transactions
"""

import time
from datetime import datetime
from collections import deque
from typing import List, Tuple
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.live import Live

from data_generator import TransactionGenerator
from fraud_detector import FraudDetector


class FraudDetectionDashboard:
    """Real-time fraud detection dashboard with live updates."""
    
    def __init__(self, max_feed_rows: int = 10, max_alerts_rows: int = 15):
        """
        Initialize the dashboard.
        
        Args:
            max_feed_rows: Maximum rows to show in live POS feed
            max_alerts_rows: Maximum rows to show in fraud alerts
        """
        self.console = Console()
        self.transaction_generator = TransactionGenerator(seed=42)
        self.fraud_detector = FraudDetector()
        
        # Initialize detector with sample transactions
        self._initialize_detector()
        
        # Data storage (using deque for efficient max-size maintenance)
        self.max_feed_rows = max_feed_rows
        self.max_alerts_rows = max_alerts_rows
        self.transaction_feed = deque(maxlen=max_feed_rows)
        self.fraud_alerts = deque(maxlen=max_alerts_rows)
        
        # Statistics
        self.total_transactions = 0
        self.total_fraud = 0
        self.avg_latency = 0.0
        self.processing_tx_id = None
        self.last_latency = 0.0
        
    def _initialize_detector(self):
        """Initialize the fraud detector with training data."""
        training_transactions = [
            self.transaction_generator.generate_one() 
            for _ in range(100)
        ]
        self.fraud_detector.train(training_transactions)
        self.console.print("[green]✓ Fraud Detector initialized and trained[/green]")
    
    def _generate_and_check_transaction(self) -> Tuple[dict, bool, str]:
        """
        Generate a transaction and check for fraud.
        
        Returns:
            Tuple of (transaction, is_fraud, reason)
        """
        start_time = time.time()
        
        # Generate transaction
        transaction = self.transaction_generator.generate_one()
        self.processing_tx_id = transaction['id'][:8]
        
        # Check for fraud
        is_fraud, reason = self.fraud_detector.check(transaction)
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        self.last_latency = latency_ms
        
        # Update statistics
        self.total_transactions += 1
        if is_fraud:
            self.total_fraud += 1
            self.fraud_alerts.append((transaction, reason))
        
        # Update average latency
        self.avg_latency = (self.avg_latency * (self.total_transactions - 1) + latency_ms) / self.total_transactions
        
        return transaction, is_fraud, reason
    
    def _create_pos_feed_table(self) -> Table:
        """Create the Live POS Feed table."""
        table = Table(
            title="LIVE POS FEED",
            show_header=True,
            header_style="bold cyan",
            border_style="cyan",
        )
        table.add_column("Card Number", style="magenta", width=15)
        table.add_column("Amount", style="green", width=10)
        table.add_column("Terminal", style="yellow", width=10)
        table.add_column("Time", style="blue", width=12)
        
        for transaction in self.transaction_feed:
            card_mask = transaction['card_mask']
            amount = f"${transaction['amount']:.2f}"
            terminal = str(transaction['terminal_id'])
            # Extract time from ISO timestamp
            timestamp = transaction['timestamp'].split('T')[1][:8]
            table.add_row(card_mask, amount, terminal, timestamp)
        
        return table
    
    def _create_detection_logic_panel(self) -> Panel:
        """Create the Detection Logic panel with processing stats."""
        stats_text = Text()
        stats_text.append("Processing Status\n", style="bold cyan")
        stats_text.append(f"Transaction ID: ", style="white")
        stats_text.append(f"{self.processing_tx_id or 'N/A'}\n", style="yellow")
        
        stats_text.append(f"Last Latency: ", style="white")
        stats_text.append(f"{self.last_latency:.2f}ms\n", style="green")
        
        stats_text.append(f"Avg Latency: ", style="white")
        stats_text.append(f"{self.avg_latency:.2f}ms\n", style="green")
        
        stats_text.append(f"Total Processed: ", style="white")
        stats_text.append(f"{self.total_transactions}\n", style="cyan")
        
        stats_text.append(f"Fraud Detected: ", style="white")
        fraud_color = "red" if self.total_fraud > 0 else "green"
        stats_text.append(f"{self.total_fraud}\n", style=fraud_color)
        
        # Model confidence (simulated based on anomaly detection)
        confidence = "High" if self.total_fraud > 0 else "Stable"
        confidence_color = "yellow" if confidence == "High" else "green"
        stats_text.append(f"Model State: ", style="white")
        stats_text.append(confidence, style=confidence_color)
        
        return Panel(
            stats_text,
            title="DETECTION LOGIC",
            border_style="yellow",
            padding=(1, 2),
        )
    
    def _create_fraud_alerts_table(self) -> Table:
        """Create the Fraud Alerts table."""
        table = Table(
            title="FRAUD ALERTS",
            show_header=True,
            header_style="bold red",
            border_style="red",
        )
        table.add_column("Time", style="white", width=12)
        table.add_column("Card", style="magenta", width=15)
        table.add_column("Amount", style="red", width=10)
        table.add_column("Reason", style="yellow", width=30)
        
        for transaction, reason in self.fraud_alerts:
            timestamp = transaction['timestamp'].split('T')[1][:8]
            card_mask = transaction['card_mask']
            amount = f"${transaction['amount']:.2f}"
            table.add_row(timestamp, card_mask, amount, reason)
        
        return table
    
    def create_layout(self) -> Layout:
        """Create the dashboard layout."""
        # Create main layout with 2 rows
        layout = Layout()
        layout.split_column(
            Layout(name="top"),
            Layout(name="bottom")
        )
        
        # Split top row into 2 columns
        layout["top"].split_row(
            Layout(name="pos_feed"),
            Layout(name="detection")
        )
        
        # Adjust heights
        layout["top"].size = 20
        layout["bottom"].size = 20
        
        # Add content to regions
        layout["pos_feed"].update(
            Panel(
                self._create_pos_feed_table(),
                border_style="cyan",
            )
        )
        layout["detection"].update(self._create_detection_logic_panel())
        layout["bottom"].update(
            Panel(
                self._create_fraud_alerts_table(),
                border_style="red",
            )
        )
        
        return layout
    
    def run(self, duration: int = 60, interval: float = 0.5):
        """
        Run the dashboard with live transaction generation.
        
        Args:
            duration: How long to run the dashboard (in seconds)
            interval: Time between transactions (in seconds)
        """
        self.console.print("\n[bold green]Starting Fraud Detection Dashboard...[/bold green]\n")
        
        start_time = time.time()
        last_transaction_time = time.time()
        
        with Live(self.create_layout(), refresh_per_second=2, console=self.console) as live:
            while (time.time() - start_time) < duration:
                current_time = time.time()
                
                # Generate transaction at specified interval
                if (current_time - last_transaction_time) >= interval:
                    transaction, is_fraud, reason = self._generate_and_check_transaction()
                    self.transaction_feed.append(transaction)
                    last_transaction_time = current_time
                
                # Update the layout
                live.update(self.create_layout())
                time.sleep(0.1)  # Small sleep to prevent CPU spinning
        
        self.console.print("\n[bold yellow]Dashboard stopped[/bold yellow]")
        self._print_final_summary()
    
    def _print_final_summary(self):
        """Print final statistics summary."""
        summary = Table(title="Session Summary", show_header=True, header_style="bold cyan")
        summary.add_column("Metric", style="cyan")
        summary.add_column("Value", style="green")
        
        summary.add_row("Total Transactions", str(self.total_transactions))
        summary.add_row("Fraud Detected", str(self.total_fraud))
        fraud_rate = (self.total_fraud / self.total_transactions * 100) if self.total_transactions > 0 else 0
        summary.add_row("Fraud Rate", f"{fraud_rate:.2f}%")
        summary.add_row("Avg Latency", f"{self.avg_latency:.2f}ms")
        
        self.console.print(summary)


def main():
    """Main entry point for the dashboard."""
    try:
        dashboard = FraudDetectionDashboard(
            max_feed_rows=10,
            max_alerts_rows=15
        )
        # Run for 300 seconds (5 minutes) with 0.5 second intervals
        dashboard.run(duration=300, interval=0.5)
    except KeyboardInterrupt:
        print("\n\n[bold yellow]Dashboard interrupted by user[/bold yellow]")
    except Exception as e:
        print(f"\n\n[bold red]Error: {e}[/bold red]")
        raise


if __name__ == "__main__":
    main()

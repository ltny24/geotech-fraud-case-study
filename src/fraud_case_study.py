"""Print the Part 1 investigation and Part 2 account switches."""
from __future__ import annotations

import argparse
from pathlib import Path

if not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_quality import DEFAULT_TRANSACTIONS, load_transactions, validate_transaction
from src.fraud_investigation import (
    SHARED_DEVICES_SQL, add_travel_metrics, analyze, haversine_km, shared_devices,
)
from src.detection_rules import flag_shared_device


def print_report(path: str | Path = DEFAULT_TRANSACTIONS) -> None:
    rows, metrics = analyze(path)
    print("DATA QUALITY")
    errors = [error for row in rows for error in validate_transaction(row)]
    print("No errors found." if not errors else "\n".join(errors))

    print("\nTRAVEL METRICS (km; km/h)")
    print("id customer previous distance_km elapsed_h speed_kmh")
    for row in metrics:
        values = [row["distance_km"], row["elapsed_hours"], row["implied_speed_kmh"]]
        formatted = ["NA" if value is None else f"{value:.1f}" for value in values]
        print(f"{row['transaction_id']:>2} {row['customer']:<5} {str(row['previous_transaction_id']):>8} "
              f"{formatted[0]:>10} {formatted[1]:>9} {formatted[2]:>9}")

    print("\nDEVICES USED BY MULTIPLE CUSTOMERS (SQLite)")
    for row in shared_devices(rows):
        print(f"{row['device_id']}: {row['customers']} ({row['customer_count']} customers)")

    print("\nACCOUNT SWITCHES ON THE SAME DEVICE (<60 min)")
    for alert in flag_shared_device(rows):
        print(f"#{alert['previous_id']} -> #{alert['transaction_id']}: "
              f"{alert['minutes']:g} min on {alert['device_id']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transactions", type=Path, default=DEFAULT_TRANSACTIONS)
    args = parser.parse_args()
    print_report(args.transactions)


if __name__ == "__main__":
    main()

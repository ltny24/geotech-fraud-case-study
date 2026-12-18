"""Reproducible, dependency-free analysis for the GeoTech case study."""

from __future__ import annotations

import argparse
import csv
import ipaddress
import math
import sqlite3
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRANSACTIONS = ROOT / "data" / "transactions.csv"
EARTH_RADIUS_KM = 6371.0088

SHARED_DEVICES_SQL = """
SELECT device_id,
       COUNT(DISTINCT customer) AS customer_count,
       GROUP_CONCAT(DISTINCT customer) AS customers
FROM transactions
WHERE device_id IS NOT NULL AND TRIM(device_id) <> ''
GROUP BY device_id
HAVING COUNT(DISTINCT customer) > 1
ORDER BY customer_count DESC, device_id;
""".strip()


def load_transactions(path: str | Path = DEFAULT_TRANSACTIONS) -> list[dict[str, str]]:
    """Load transaction rows from a UTF-8 CSV file."""
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _finite_float(value: object) -> float | None:
    try:
        result = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _parse_timestamp(row: dict[str, object]) -> datetime | None:
    try:
        return datetime.fromisoformat(str(row.get("timestamp_vn", "")))
    except (TypeError, ValueError):
        return None


def validate_transaction(row: dict[str, object]) -> list[str]:
    """Return data-quality errors. Unusual-but-valid values are not errors."""
    errors: list[str] = []
    tx_id = row.get("transaction_id", "?")

    if _parse_timestamp(row) is None:
        errors.append(f"transaction {tx_id}: invalid timestamp")

    amount = _finite_float(row.get("amount_vnd"))
    if amount is None or amount <= 0:
        errors.append(f"transaction {tx_id}: amount must be a positive number")

    latitude = _finite_float(row.get("latitude"))
    longitude = _finite_float(row.get("longitude"))
    if latitude is None or not -90 <= latitude <= 90:
        errors.append(f"transaction {tx_id}: latitude missing, non-numeric, or outside [-90, 90]")
    if longitude is None or not -180 <= longitude <= 180:
        errors.append(f"transaction {tx_id}: longitude missing, non-numeric, or outside [-180, 180]")

    try:
        ipaddress.ip_address(str(row.get("ip_address", "")).strip())
    except ValueError:
        errors.append(f"transaction {tx_id}: invalid IP address syntax")

    if not str(row.get("customer", "")).strip():
        errors.append(f"transaction {tx_id}: missing customer")
    if not str(row.get("device_id", "")).strip():
        errors.append(f"transaction {tx_id}: missing device ID")
    return errors


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km; coordinates must already be validated."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, a)))


def _has_valid_coordinates(row: dict[str, object]) -> bool:
    latitude = _finite_float(row.get("latitude"))
    longitude = _finite_float(row.get("longitude"))
    return (
        latitude is not None and -90 <= latitude <= 90
        and longitude is not None and -180 <= longitude <= 180
    )


def add_travel_metrics(rows: Iterable[dict[str, str]]) -> list[dict[str, object]]:
    """Add previous-row, distance, elapsed time, and implied speed per customer."""
    ordered = sorted(
        rows,
        key=lambda row: (
            row["customer"],
            _parse_timestamp(row) is None,
            _parse_timestamp(row) or datetime.max,
            row.get("transaction_id", ""),
        ),
    )
    previous: dict[str, dict[str, str]] = {}
    result: list[dict[str, object]] = []
    for row in ordered:
        item: dict[str, object] = dict(row)
        prior = previous.get(row["customer"])
        item["previous_transaction_id"] = prior["transaction_id"] if prior else ""
        item["distance_km"] = None
        item["elapsed_hours"] = None
        item["implied_speed_kmh"] = None
        t0 = _parse_timestamp(prior) if prior else None
        t1 = _parse_timestamp(row)
        if prior and t0 and t1 and _has_valid_coordinates(row) and _has_valid_coordinates(prior):
            elapsed = (t1 - t0).total_seconds() / 3600
            if elapsed > 0:
                distance = haversine_km(
                    float(prior["latitude"]), float(prior["longitude"]),
                    float(row["latitude"]), float(row["longitude"]),
                )
                item["distance_km"] = distance
                item["elapsed_hours"] = elapsed
                item["implied_speed_kmh"] = distance / elapsed
        # Keep the actual prior row, even when invalid, so the next transition
        # is explicitly unavailable rather than silently skipping an event.
        previous[row["customer"]] = row
        result.append(item)
    return result


def shared_devices(rows: Iterable[dict[str, str]]) -> list[dict[str, object]]:
    """Run the assignment's cross-customer shared-device query in SQLite."""
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE TABLE transactions (customer TEXT, device_id TEXT)")
        connection.executemany(
            "INSERT INTO transactions(customer, device_id) VALUES (?, ?)",
            [(row["customer"], row["device_id"]) for row in rows],
        )
        cursor = connection.execute(SHARED_DEVICES_SQL)
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, values)) for values in cursor.fetchall()]
    finally:
        connection.close()


def flag_shared_device(
    row: dict[str, str], device_customers: dict[str, set[str]]
) -> bool:
    """Part 2 signal: device ID appears on at least two customer accounts."""
    return len(device_customers.get(row.get("device_id", ""), set())) > 1


def analyze(path: str | Path = DEFAULT_TRANSACTIONS) -> tuple[list[dict[str, str]], list[dict[str, object]]]:
    rows = load_transactions(path)
    return rows, add_travel_metrics(rows)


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

    customer_sets: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        customer_sets[row["device_id"]].add(row["customer"])
    print("\nSHARED-DEVICE SIGNAL")
    for row in rows:
        if flag_shared_device(row, customer_sets):
            print(f"transaction {row['transaction_id']}: shared device {row['device_id']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transactions", type=Path, default=DEFAULT_TRANSACTIONS)
    args = parser.parse_args()
    print_report(args.transactions)


if __name__ == "__main__":
    main()

"""CSV loading, Vietnam timestamps and field validation."""
from __future__ import annotations

import csv
import ipaddress
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRANSACTIONS = ROOT / "data" / "transactions.csv"
VN = timezone(timedelta(hours=7))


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


def parse_timestamp(row: dict[str, object]) -> datetime | None:
    try:
        timestamp = datetime.fromisoformat(str(row.get("timestamp_vn", "")).strip())
    except (TypeError, ValueError):
        return None
    # The assignment records all offset-free times in Vietnam, even for foreign purchases.
    return timestamp.replace(tzinfo=VN) if timestamp.tzinfo is None else timestamp.astimezone(VN)


def validate_transaction(row: dict[str, object]) -> list[str]:
    """Return data-quality errors. Unusual-but-valid values are not errors."""
    errors: list[str] = []
    tx_id = row.get("transaction_id", "?")

    if parse_timestamp(row) is None:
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

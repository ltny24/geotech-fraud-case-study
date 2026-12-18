"""Part 1: compare consecutive purchases and find devices shared across accounts."""
from __future__ import annotations

import math
import sqlite3
from pathlib import Path
from typing import Iterable

from .data_quality import DEFAULT_TRANSACTIONS, ROOT, _finite_float, load_transactions, parse_timestamp


EARTH_RADIUS_KM = 6371.0088
SHARED_DEVICES_SQL = (ROOT / "sql/shared_devices.sql").read_text(encoding="utf-8").strip()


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
            parse_timestamp(row) is None,
            parse_timestamp(row) or datetime.max,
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
        t0 = parse_timestamp(prior) if prior else None
        t1 = parse_timestamp(row)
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


def analyze(path: str | Path = DEFAULT_TRANSACTIONS) -> tuple[list[dict[str, str]], list[dict[str, object]]]:
    rows = load_transactions(path)
    return rows, add_travel_metrics(rows)

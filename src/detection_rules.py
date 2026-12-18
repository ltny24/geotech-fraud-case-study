"""Part 2: replay same-device purchases in time order."""
from __future__ import annotations

from datetime import timedelta
from itertools import groupby
from typing import Iterable

from .data_quality import parse_timestamp


def flag_shared_device(
    rows: Iterable[dict[str, str]], window_minutes: int = 60
) -> list[dict[str, object]]:
    """Flag a change of account since the previous event on the same device."""
    if window_minutes <= 0:
        raise ValueError("window_minutes must be positive")
    window = timedelta(minutes=window_minutes)
    events = []
    for row in rows:
        time = parse_timestamp(row)
        device = row.get("device_id")
        customer = row.get("customer")
        if (time is None or
                not isinstance(device, str) or not device.strip() or
                not isinstance(customer, str) or not customer.strip()):
            continue
        events.append((time, device.strip(), customer.strip(), row["transaction_id"]))

    # Equal timestamps do not establish an order. Only score unambiguous pairs.
    previous = {}
    alerts = []
    events.sort(key=lambda event: event[:2])
    for (time, device), group in groupby(events, key=lambda event: event[:2]):
        _, _, customer, tx_id = next(group)
        if next(group, None) is not None:
            previous.pop(device, None)
            continue
        prior = previous.get(device)
        if prior:
            last_time, last_customer, last_id = prior
            gap = time - last_time
            if gap < window and gap > timedelta(0) and customer != last_customer:
                alerts.append({"device_id": device, "previous_id": last_id,
                               "transaction_id": tx_id, "customer": customer,
                               "minutes": gap.total_seconds() / 60})
        previous[device] = (time, customer, tx_id)
    return alerts

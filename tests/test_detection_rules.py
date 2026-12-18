import unittest

from src.data_quality import load_transactions
from src.detection_rules import flag_shared_device
from src.fraud_investigation import add_travel_metrics


class DeviceSwitchTests(unittest.TestCase):
    def test_pdf_times_without_offsets(self):
        rows = load_transactions()
        for row in rows:
            row["timestamp_vn"] = row["timestamp_vn"][:16].replace("T", " ")
        self.assertEqual([(a["previous_id"], a["transaction_id"], a["minutes"])
                          for a in flag_shared_device(rows)], [("19", "8", 6), ("8", "20", 8)])

    def test_mixed_offset_and_vietnam_local_time(self):
        rows = load_transactions()
        rows[7]["timestamp_vn"] = "2020-09-19 20:42"
        rows[19]["timestamp_vn"] = "2020-09-19T13:50:00+00:00"
        self.assertEqual([a["minutes"] for a in flag_shared_device(rows)], [6, 8])
        travel = {r["transaction_id"]: r for r in add_travel_metrics(rows)}
        self.assertAlmostEqual(travel["20"]["elapsed_hours"] * 60, 14)
        self.assertAlmostEqual(travel["9"]["elapsed_hours"] * 60, 796)

    def test_case_replay_in_reverse_input_order(self):
        alerts = flag_shared_device(reversed(load_transactions()))
        self.assertEqual([(a["previous_id"], a["transaction_id"], a["minutes"])
                          for a in alerts], [("19", "8", 6), ("8", "20", 8)])

    def test_strict_time_window_and_no_repeated_alerts(self):
        first, second = load_transactions()[:2]
        other = dict(second, device_id=first["device_id"], customer="Lan",
                     timestamp_vn="2020-09-02T19:42:00+07:00")
        repeat = dict(other, transaction_id="3", timestamp_vn="2020-09-02T19:43:00+07:00")
        self.assertEqual(len(flag_shared_device([first, other, repeat])), 1)
        self.assertEqual(flag_shared_device([first, repeat]), [])
        self.assertEqual(flag_shared_device([first, other], window_minutes=59), [])

    def test_unknown_device_rotated_id_and_ties(self):
        first, second = load_transactions()[:2]
        other = dict(second, customer="Lan", timestamp_vn="2020-09-02T18:45:00+07:00")
        self.assertEqual(flag_shared_device([first, other]), [])
        self.assertEqual(flag_shared_device([dict(first, device_id=""), dict(other, device_id="")]), [])
        tied = dict(first, customer="Minh", transaction_id="3")
        self.assertEqual(flag_shared_device([first, tied, dict(other, device_id=first["device_id"])]), [])

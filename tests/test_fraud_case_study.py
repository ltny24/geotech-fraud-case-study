import unittest

from src.data_quality import validate_transaction
from src.fraud_investigation import add_travel_metrics


class DataQualityTests(unittest.TestCase):
    def test_out_of_range_latitude_is_data_error(self):
        row = {
            "transaction_id": "7",
            "customer": "Thao",
            "timestamp_vn": "2020-09-18T23:40:00+07:00",
            "amount_vnd": "3500000",
            "latitude": "-92.253425",
            "longitude": "-12.568422",
            "ip_address": "98.139.212.180",
            "device_id": "86310E68-9C9A-437E-9EA7-58CCD3DEB168",
        }
        errors = validate_transaction(row)
        self.assertTrue(any("latitude" in error for error in errors))
        self.assertFalse(any("longitude" in error for error in errors))

    def test_valid_but_remote_coordinates_are_not_data_errors(self):
        row = {
            "transaction_id": "6",
            "customer": "Thao",
            "timestamp_vn": "2020-09-16T21:15:00+07:00",
            "amount_vnd": "3200000",
            "latitude": "-30.418506",
            "longitude": "-131.569966",
            "ip_address": "173.166.175.121",
            "device_id": "00:9D:6B:0D:03:0C",
        }
        self.assertEqual(validate_transaction(row), [])

    def test_bad_coordinate_blocks_distance_for_that_transition(self):
        good = {
            "transaction_id": "1", "customer": "Thao",
            "timestamp_vn": "2020-09-02T18:43:00+07:00", "amount_vnd": "1000000",
            "latitude": "10.7721095", "longitude": "106.6982784",
            "ip_address": "118.69.35.205", "device_id": "known",
        }
        bad = {**good, "transaction_id": "2", "timestamp_vn": "2020-09-03T18:43:00+07:00", "latitude": "-92"}
        next_row = {**good, "transaction_id": "3", "timestamp_vn": "2020-09-04T18:43:00+07:00"}
        result = add_travel_metrics([good, bad, next_row])
        by_id = {row["transaction_id"]: row for row in result}
        self.assertIsNone(by_id["2"]["distance_km"])
        self.assertIsNone(by_id["3"]["distance_km"])
        self.assertEqual(by_id["3"]["previous_transaction_id"], "2")

    def test_bad_ip_does_not_block_valid_coordinate_distance(self):
        first = {
            "transaction_id": "8", "customer": "Thao",
            "timestamp_vn": "2020-09-19T20:42:00+07:00", "amount_vnd": "2000000",
            "latitude": "38.897197", "longitude": "-77.037511",
            "ip_address": "156.33.242.9", "device_id": "shared",
        }
        next_row = {
            **first, "transaction_id": "9", "timestamp_vn": "2020-09-20T09:58:00+07:00",
            "latitude": "10.772836", "longitude": "106.697952", "ip_address": "156.33.341.9",
        }
        result = add_travel_metrics([first, next_row])
        self.assertIsNotNone(result[1]["distance_km"])


if __name__ == "__main__":
    unittest.main()

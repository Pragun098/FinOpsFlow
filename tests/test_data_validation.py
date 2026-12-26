
import unittest
import pandas as pd

from src.data_validation import (
    validate_required_columns,
    validate_numeric_columns,
    validate_date_columns
)


class TestDataValidation(unittest.TestCase):

    # Required column tests

    def test_all_required_columns_present(self):
        df = pd.DataFrame({
            "ProviderName": ["AWS"],
            "BilledCost": [120.50],
        })

        self.assertTrue(
            validate_required_columns(
                df, ["ProviderName", "BilledCost"]
            )
        )

    def test_missing_required_column(self):
        df = pd.DataFrame({
            "ProviderName": ["AWS"]
        })

        with self.assertRaisesRegex(ValueError, "BilledCost"):
            validate_required_columns(
                df, ["ProviderName", "BilledCost"]
            )

    def test_empty_required_columns(self):
        df = pd.DataFrame({
            "ProviderName": ["AWS"]
        })

        self.assertTrue(validate_required_columns(df, []))

    # Numeric validation tests

    def test_valid_numeric_columns(self):
        df = pd.DataFrame({
            "BilledCost": [100.50, 200.75, None]
        })

        self.assertTrue(
            validate_numeric_columns(df, ["BilledCost"])
        )

    def test_invalid_numeric_values(self):
        df = pd.DataFrame({
            "BilledCost": [100.50, "invalid", 200.75]
        })

        with self.assertRaisesRegex(ValueError, "non-numeric"):
            validate_numeric_columns(df, ["BilledCost"])

    def test_infinite_numeric_values(self):
        df = pd.DataFrame({
            "BilledCost": [100.50, float("inf")]
        })

        with self.assertRaisesRegex(ValueError, "infinite"):
            validate_numeric_columns(df, ["BilledCost"])

    # Date validation tests

    def test_valid_date_columns(self):
        df = pd.DataFrame({
            "ChargePeriodStart": [
                "2026-12-01",
                "2026-12-02",
                None
            ]
        })

        self.assertTrue(
            validate_date_columns(df, ["ChargePeriodStart"])
        )

    def test_invalid_date_values(self):
        df = pd.DataFrame({
            "ChargePeriodStart": [
                "2026-12-01",
                "not-a-date"
            ]
        })

        with self.assertRaisesRegex(ValueError, "invalid date"):
            validate_date_columns(df, ["ChargePeriodStart"])

    def test_missing_date_column(self):
        df = pd.DataFrame({
            "ProviderName": ["AWS"]
        })

        with self.assertRaisesRegex(ValueError, "ChargePeriodStart"):
            validate_date_columns(df, ["ChargePeriodStart"])


if __name__ == "__main__":
    unittest.main()

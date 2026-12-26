import unittest
import pandas as pd

from src.data_validation import validate_required_columns


class TestRequiredColumnsValidation(unittest.TestCase):

    def test_all_required_columns_present(self):
        # Create a sample dataset containing all required columns.
        df = pd.DataFrame({
            "ProviderName": ["AWS"],
            "BilledCost": [120.50],
        })

        required = ["ProviderName", "BilledCost"]

        # Validation should succeed when every column exists.
        self.assertTrue(validate_required_columns(df, required))

    def test_missing_required_column(self):
        # Create a dataset with one required column missing.
        df = pd.DataFrame({
            "ProviderName": ["AWS"],
        })

        required = ["ProviderName", "BilledCost"]

        # Validation should raise an error identifying the missing column.
        with self.assertRaisesRegex(ValueError, "BilledCost"):
            validate_required_columns(df, required)

    def test_empty_required_columns(self):
        # An empty list means there are no column requirements.
        df = pd.DataFrame({"ProviderName": ["AWS"]})

        self.assertTrue(validate_required_columns(df, []))


if __name__ == "__main__":
    unittest.main()

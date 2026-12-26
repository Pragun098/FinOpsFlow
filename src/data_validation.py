
import pandas as pd


def validate_required_columns(
    df: pd.DataFrame,
    required_columns: list[str]
) -> bool:
    """Check that all required columns exist in the dataset."""

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Dataset is missing required columns: "
            + ", ".join(missing_columns)
        )

    print("Required column validation successful.")
    return True


def validate_numeric_columns(
    df: pd.DataFrame,
    numeric_columns: list[str]
) -> bool:
    """
    Check that specified columns contain valid numeric values.

    Missing values are allowed. Non-numeric and infinite values
    are reported as invalid.
    """

    for column in numeric_columns:

        if column not in df.columns:
            raise ValueError(f"Missing numeric column: {column}")

        # Convert values temporarily to check whether they are numeric.
        numeric_values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        # Find non-empty values that could not be converted.
        invalid_values = df[column].notna() & numeric_values.isna()

        if invalid_values.any():
            raise ValueError(
                f"Column '{column}' contains non-numeric values."
            )

        # Infinite values are not valid billing amounts or quantities.
        infinite_values = numeric_values.isin(
            [float("inf"), float("-inf")]
        )

        if infinite_values.any():
            raise ValueError(
                f"Column '{column}' contains infinite values."
            )

    print("Numeric column validation successful.")
    return True


def validate_date_columns(
    df: pd.DataFrame,
    date_columns: list[str]
) -> bool:
    """
    Check that specified columns contain valid date values.

    Missing dates are allowed. Invalid non-empty dates are reported.
    """

    for column in date_columns:

        if column not in df.columns:
            raise ValueError(f"Missing date column: {column}")

        # Convert values temporarily to check date validity.
        parsed_dates = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        # Identify non-empty values that could not be parsed.
        invalid_dates = df[column].notna() & parsed_dates.isna()

        if invalid_dates.any():
            raise ValueError(
                f"Column '{column}' contains invalid date values."
            )

    print("Date column validation successful.")
    return True

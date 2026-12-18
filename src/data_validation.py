import pandas as pd


def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> bool:
    """Check that a dataset contains every column required by the analysis."""
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Dataset is missing required columns: "
            + ", ".join(missing_columns)
        )

    print("Data validation successful: all required columns are present.")
    return True

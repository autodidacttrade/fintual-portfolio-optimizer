
import pandas as pd


def load_returns_csv(source):
    """
    Load and validate historical daily asset returns from a CSV file.

    Parameters:
        source: File path, file object or Django UploadedFile.

    Returns:
        DataFrame indexed by date, with one numeric column per asset.
    """

    try:
        df = pd.read_csv(source)
    except Exception as exc:
        raise ValueError(f"Could not read CSV file: {exc}")

    if df.empty:
        raise ValueError("The CSV file is empty.")

    # Normalize column names
    df.columns = [str(col).strip() for col in df.columns]

    # The first column contains the dates
    date_column = df.columns[0]
    df = df.rename(columns={date_column: "date"})

    # Validate asset columns
    asset_columns = list(df.columns[1:])

    if not asset_columns:
        raise ValueError("The CSV must contain at least one asset.")

    if any(not col for col in asset_columns):
        raise ValueError("Asset column names cannot be empty.")

    if len(asset_columns) != len(set(asset_columns)):
        raise ValueError("Duplicate asset column names were found.")

    # Parse dates
    df["date"] = pd.to_datetime(
        df["date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    if df["date"].isna().any():
        raise ValueError("The CSV contains invalid or missing dates.")

    # Convert returns to numeric values
    for column in asset_columns:
        original = df[column]
        converted = pd.to_numeric(original, errors="coerce")

        invalid = original.notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"Column '{column}' contains non-numeric values."
            )

        df[column] = converted

    # Remove observations where all asset returns are missing
    df = df.dropna(subset=asset_columns, how="all")

    # Reject partially missing observations
    if df[asset_columns].isna().any().any():
        raise ValueError(
            "The CSV contains partially missing returns. "
            "Please review the historical data."
        )

  # Reject infinite values
    if df[asset_columns].isin([float("inf"), float("-inf")]).any().any():
        raise ValueError("The CSV contains infinite return values.")

    # Reject duplicate dates
    if df["date"].duplicated().any():
        raise ValueError("Duplicate dates were found.")

    # Sort chronologically
    df = df.sort_values("date")

    if len(df) < 2:
        raise ValueError("At least two observations are required.")

    # Use dates as index
    df = df.set_index("date")

    return df

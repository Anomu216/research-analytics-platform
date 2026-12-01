
import re
import pandas as pd
from io import BytesIO


def format_number(value, decimals=2):
    """Format a numeric value with thousands separators."""
    if pd.isna(value):
        return "Missing"

    return f"{value:,.{decimals}f}"


def format_percentage(value, decimals=1):
    """Format a proportion as a percentage."""
    if pd.isna(value):
        return "Missing"

    return f"{value * 100:,.{decimals}f}%"


def format_file_size(size_bytes):
    """Convert file size in bytes into a readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"

    if size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.2f} KB"

    if size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.2f} MB"

    return f"{size_bytes / (1024 ** 3):.2f} GB"


def sanitize_filename(filename):
    """Remove unsafe characters from a filename."""
    filename = re.sub(r"[^\w.-]", "_", str(filename))
    filename = re.sub(r"_+", "_", filename)
    return filename.strip("._")


def get_numeric_columns(df):
    """Return the names of numeric variables."""
    return df.select_dtypes(include="number").columns.tolist()


def get_categorical_columns(df):
    """Return the names of categorical variables."""
    return df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()


def get_datetime_columns(df):
    """Return the names of datetime variables."""
    return df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()


def validate_columns(df, columns):
    """Check whether requested columns exist in a dataset."""
    missing = [column for column in columns if column not in df.columns]

    if missing:
        raise ValueError(f"Columns not found in dataset: {missing}")

    return True


def get_dataset_summary(df):
    """Generate a compact summary of a dataset."""
    return {
        "observations": int(df.shape[0]),
        "variables": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_variables": len(get_numeric_columns(df)),
        "categorical_variables": len(get_categorical_columns(df)),
        "datetime_variables": len(get_datetime_columns(df))
    }


def export_to_csv(df):
    """Prepare a DataFrame for CSV download."""
    return df.to_csv(index=False).encode("utf-8-sig")


def export_to_excel(df, sheet_name="Data"):
    """Prepare a DataFrame for Excel download."""
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name[:31]
        )

    output.seek(0)
    return output.getvalue()


def calculate_missing_percentage(df):
    """Calculate missing values and percentages per variable."""
    result = pd.DataFrame({
        "variable": df.columns,
        "missing_count": df.isna().sum().values,
        "missing_percentage": (
            df.isna().mean().values * 100
        ).round(2)
    })

    return result.sort_values(
        "missing_percentage",
        ascending=False
    ).reset_index(drop=True)

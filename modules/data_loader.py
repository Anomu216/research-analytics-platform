
import pandas as pd

from pathlib import Path
from config import DEMO_DATASET, MAX_UPLOAD_SIZE_MB


# DEMONSTRATION DATA LOADER


def load_demo_data():
    """
    Load the built-in EMTCT demonstration dataset.
    """

    if not DEMO_DATASET.exists():
        raise FileNotFoundError(
            f"Demo dataset not found: {DEMO_DATASET}"
        )

    df = pd.read_csv(DEMO_DATASET)

    return df


# CSV LOADER

def load_csv(file):
    """
    Load a CSV file with encoding fallback.
    """

    try:
        return pd.read_csv(file)

    except UnicodeDecodeError:
        file.seek(0)

        return pd.read_csv(
            file,
            encoding="latin-1"
        )


# EXCEL LOADER

def load_excel(file):
    """Load an Excel workbook."""

    filename = file.name.lower()

    if filename.endswith(".xlsx"):
        engine = "openpyxl"

    elif filename.endswith(".xls"):
        engine = "xlrd"

    else:
        raise ValueError("Unsupported Excel format.")

    return pd.read_excel(file, engine=engine)

# GENERAL UPLOAD HANDLER

def load_uploaded_data(uploaded_file):
    """
    Load an uploaded CSV or Excel file.
    """

    if uploaded_file is None:
        raise ValueError("No file was provided.")

    filename = uploaded_file.name.lower()

    # Check file size
    file_size_mb = uploaded_file.size / (1024 * 1024)

    if file_size_mb > MAX_UPLOAD_SIZE_MB:
        raise ValueError(
            f"File exceeds the maximum size of "
            f"{MAX_UPLOAD_SIZE_MB} MB."
        )

    # Identify file format
    if filename.endswith(".csv"):

        df = load_csv(uploaded_file)

    elif filename.endswith(".xlsx"):

        df = load_excel(uploaded_file)

    else:

        raise ValueError(
            "Unsupported file format. "
            "Please upload a CSV or XLSX file."
        )

    if df.empty:
        raise ValueError("The uploaded file contains no records.")

    return df


# DATASET VALIDATION

def validate_dataset(df):
    """
    Perform basic structural validation.
    """

    errors = []

    if not isinstance(df, pd.DataFrame):
        errors.append("Input is not a pandas DataFrame.")

        return errors

    if df.empty:
        errors.append("Dataset has no observations.")

    if len(df.columns) == 0:
        errors.append("Dataset has no variables.")

    if df.columns.duplicated().any():
        errors.append("Dataset contains duplicate column names.")

    if df.columns.isna().any():
        errors.append("Dataset contains missing column names.")

    return errors


# DATASET PROFILING

def profile_dataset(df):
    """
    Generate general dataset profiling statistics.
    """

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    datetime_columns = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    return {

        "rows": df.shape[0],

        "columns": df.shape[1],

        "missing_values": int(
            df.isna().sum().sum()
        ),

        "duplicate_rows": int(
            df.duplicated().sum()
        ),

        "numeric_columns": numeric_columns,

        "categorical_columns": categorical_columns,

        "datetime_columns": datetime_columns,

        "memory_usage_kb": round(
            float(df.memory_usage(deep=True).sum()/1024),
            2
        )

    }

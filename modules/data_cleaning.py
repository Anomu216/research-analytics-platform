
import re
import pandas as pd


# ==================================================
# 1. MISSING VALUE ASSESSMENT
# ==================================================

def assess_missing_values(df):
    """
    Assess missing values for every variable.
    """

    summary = pd.DataFrame({
        "Variable": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Count": df.isna().sum().values,
        "Missing Percentage": (
            df.isna().mean().values * 100
        ).round(2),
        "Observed Count": df.notna().sum().values
    })

    return summary.sort_values(
        "Missing Percentage",
        ascending=False
    ).reset_index(drop=True)


# ==================================================
# 2. DUPLICATE RECORD ASSESSMENT
# ==================================================

def assess_duplicates(df):
    """
    Identify completely duplicated records.
    """

    duplicate_mask = df.duplicated(keep=False)

    duplicate_records = df.loc[duplicate_mask].copy()

    return {
        "count": int(df.duplicated().sum()),
        "records": duplicate_records
    }


# ==================================================
# 3. COLUMN NAME STANDARDIZATION
# ==================================================

def standardize_column_names(df):
    """
    Standardize variable names.

    Examples:
    Patient ID -> patient_id
    Date of Birth -> date_of_birth
    """

    cleaned = df.copy()

    cleaned.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(
                r"[^a-zA-Z0-9]+",
                "_",
                str(column).strip().lower()
            )
        ).strip("_")
        for column in cleaned.columns
    ]

    if cleaned.columns.duplicated().any():
        raise ValueError(
            "Standardization produced duplicate column names. "
            "Please resolve the conflicting names manually."
        )

    return cleaned


# ==================================================
# 4. DATA TYPE SUMMARY
# ==================================================

def assess_data_types(df):
    """
    Summarize variable data types.
    """

    summary = pd.DataFrame({
        "Variable": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Unique Values": df.nunique(dropna=True).values,
        "Missing Values": df.isna().sum().values
    })

    return summary


# ==================================================
# 5. MISSING VALUE HANDLING
# ==================================================

def handle_missing_values(
    df,
    strategy="retain",
    columns=None
):
    """
    Handle missing values using an explicitly selected strategy.

    Strategies:
    retain: Keep missing values unchanged.
    drop: Remove rows with missing values in selected columns.
    mean: Impute numeric variables using the mean.
    median: Impute numeric variables using the median.
    mode: Impute using the most frequent observed value.
    """

    cleaned = df.copy()

    if columns is None:
        columns = cleaned.columns.tolist()

    if strategy == "retain":

        pass

    elif strategy == "drop":

        cleaned = cleaned.dropna(subset=columns)

    elif strategy in ["mean", "median", "mode"]:

        for column in columns:

            if cleaned[column].isna().sum() == 0:
                continue

            if strategy == "mean":

                if not pd.api.types.is_numeric_dtype(
                    cleaned[column]
                ):
                    raise TypeError(
                        f"{column} is not numeric."
                    )

                fill_value = cleaned[column].mean()

            elif strategy == "median":

                if not pd.api.types.is_numeric_dtype(
                    cleaned[column]
                ):
                    raise TypeError(
                        f"{column} is not numeric."
                    )

                fill_value = cleaned[column].median()

            else:

                modes = cleaned[column].mode(dropna=True)

                if modes.empty:
                    continue

                fill_value = modes.iloc[0]

            cleaned[column] = cleaned[column].fillna(
                fill_value
            )

    else:

        raise ValueError(
            f"Unsupported missing-value strategy: {strategy}"
        )

    return cleaned


# ==================================================
# 6. DUPLICATE REMOVAL
# ==================================================

def remove_duplicates(df):
    """
    Remove completely duplicated records.
    """

    cleaned = df.drop_duplicates().copy()

    removed = len(df) - len(cleaned)

    return cleaned, removed


# ==================================================
# 7. CLEANING SUMMARY
# ==================================================

def generate_cleaning_summary(original, cleaned):
    """
    Compare original and cleaned datasets.
    """

    return {
        "original_rows": len(original),
        "cleaned_rows": len(cleaned),

        "rows_removed": len(original) - len(cleaned),

        "original_missing": int(
            original.isna().sum().sum()
        ),

        "cleaned_missing": int(
            cleaned.isna().sum().sum()
        ),

        "original_duplicates": int(
            original.duplicated().sum()
        ),

        "cleaned_duplicates": int(
            cleaned.duplicated().sum()
        )
    }

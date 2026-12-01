
import numpy as np
import pandas as pd

from scipy import stats


# ==================================================
# 1. VARIABLE CLASSIFICATION
# ==================================================

def classify_variables(df):
    """Classify variables by their pandas data types."""

    numeric = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    datetime = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    return {
        "numeric": numeric,
        "categorical": categorical,
        "datetime": datetime
    }


# ==================================================
# 2. DESCRIPTIVE STATISTICS
# ==================================================

def descriptive_statistics(df, columns=None):
    """
    Calculate descriptive statistics for numeric variables.
    Missing values are excluded variable by variable.
    """

    if columns is None:
        columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

    if not columns:
        return pd.DataFrame()

    result = df[columns].describe().T

    result["missing"] = df[columns].isna().sum()
    result["missing_percent"] = (
        df[columns].isna().mean() * 100
    ).round(2)

    result["median"] = df[columns].median()
    result["variance"] = df[columns].var()
    result["skewness"] = df[columns].skew()
    result["kurtosis"] = df[columns].kurtosis()

    return result.reset_index(names="variable")


# ==================================================
# 3. FREQUENCY DISTRIBUTIONS
# ==================================================

def frequency_distribution(
    df,
    column,
    include_missing=True
):
    """
    Generate frequency and percentage distributions.
    """

    frequencies = df[column].value_counts(
        dropna=not include_missing
    )

    result = pd.DataFrame({
        "category": frequencies.index.astype(str),
        "frequency": frequencies.values
    })

    result["percentage"] = (
        result["frequency"] / len(df) * 100
    ).round(2)

    return result.reset_index(drop=True)


# ==================================================
# 4. CORRELATION ANALYSIS
# ==================================================

def correlation_matrix(
    df,
    columns=None,
    method="pearson"
):
    """
    Calculate correlations between numeric variables.

    Supported methods: pearson, spearman, kendall.
    """

    if method not in ["pearson", "spearman", "kendall"]:
        raise ValueError("Unsupported correlation method.")

    if columns is None:
        columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

    if len(columns) < 2:
        raise ValueError(
            "Select at least two numeric variables."
        )

    return df[columns].corr(method=method)


# ==================================================
# 5. NORMALITY TEST
# ==================================================

def normality_test(series):
    """
    Shapiro-Wilk normality test.

    Returns test statistic and p-value.
    """

    values = series.dropna().astype(float)

    if len(values) < 3:
        raise ValueError(
            "At least 3 non-missing observations are required."
        )

    if len(values) > 5000:
        raise ValueError(
            "Shapiro-Wilk is limited to 5,000 observations here. "
            "Consider another normality assessment."
        )

    if values.nunique() < 2:
        raise ValueError(
            "Normality cannot be assessed for constant data."
        )

    statistic, p_value = stats.shapiro(values)

    return {
        "test": "Shapiro-Wilk",
        "statistic": float(statistic),
        "p_value": float(p_value),
        "interpretation": (
            "Evidence against normality"
            if p_value < 0.05
            else "Insufficient evidence against normality"
        )
    }


# ==================================================
# 6. INDEPENDENT T-TEST
# ==================================================

def independent_t_test(
    df,
    outcome,
    group,
    equal_var=False
):
    """
    Compare a numeric outcome between two independent groups.

    Uses Welch's t-test by default.
    """

    groups = df[group].dropna().unique()

    if len(groups) != 2:
        raise ValueError(
            "The grouping variable must contain exactly two groups."
        )

    group1 = df.loc[
        df[group] == groups[0], outcome
    ].dropna()

    group2 = df.loc[
        df[group] == groups[1], outcome
    ].dropna()

    if len(group1) < 2 or len(group2) < 2:
        raise ValueError(
            "Each group must have at least two observations."
        )

    statistic, p_value = stats.ttest_ind(
        group1,
        group2,
        equal_var=equal_var
    )

    return {
        "test": "Independent samples t-test",
        "group_1": str(groups[0]),
        "group_2": str(groups[1]),
        "mean_group_1": float(group1.mean()),
        "mean_group_2": float(group2.mean()),
        "difference_in_means": float(
            group1.mean() - group2.mean()
        ),
        "statistic": float(statistic),
        "p_value": float(p_value),
        "interpretation": (
            "Statistically significant difference"
            if p_value < 0.05
            else "No statistically significant difference"
        )
    }


# ==================================================
# 7. MANN-WHITNEY U TEST
# ==================================================

def mann_whitney_test(df, outcome, group):
    """
    Non-parametric comparison of two independent groups.
    """

    groups = df[group].dropna().unique()

    if len(groups) != 2:
        raise ValueError(
            "The grouping variable must contain exactly two groups."
        )

    group1 = df.loc[
        df[group] == groups[0], outcome
    ].dropna()

    group2 = df.loc[
        df[group] == groups[1], outcome
    ].dropna()

    if len(group1) == 0 or len(group2) == 0:
        raise ValueError(
            "Both groups must contain observations."
        )

    statistic, p_value = stats.mannwhitneyu(
        group1,
        group2,
        alternative="two-sided"
    )

    return {
        "test": "Mann-Whitney U test",
        "group_1": str(groups[0]),
        "group_2": str(groups[1]),
        "median_group_1": float(group1.median()),
        "median_group_2": float(group2.median()),
        "statistic": float(statistic),
        "p_value": float(p_value)
    }


# ==================================================
# 8. CHI-SQUARE TEST OF INDEPENDENCE
# ==================================================

def chi_square_test(df, variable1, variable2):
    """
    Test association between two categorical variables.
    """

    contingency_table = pd.crosstab(
        df[variable1],
        df[variable2]
    )

    if contingency_table.shape[0] < 2 or contingency_table.shape[1] < 2:
        raise ValueError(
            "Both variables must have at least two observed categories."
        )

    chi2, p_value, degrees_freedom, expected = (
        stats.chi2_contingency(contingency_table)
    )

    return {
        "test": "Chi-square test of independence",
        "chi_square": float(chi2),
        "degrees_of_freedom": int(degrees_freedom),
        "p_value": float(p_value),
        "expected_frequencies": pd.DataFrame(
            expected,
            index=contingency_table.index,
            columns=contingency_table.columns
        ),
        "contingency_table": contingency_table
    }

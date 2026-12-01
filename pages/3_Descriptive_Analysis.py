
import streamlit as st
import pandas as pd

from modules.statistics import (
    classify_variables,
    descriptive_statistics,
    frequency_distribution
)

from modules.visualizations import (
    create_histogram,
    create_boxplot,
    create_bar_chart,
    create_pie_chart
)

from modules.utilities import export_to_csv


st.set_page_config(
    page_title="Descriptive Analysis | Research Analytics",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Descriptive Analysis")

st.markdown(
    "Explore distributions, summary statistics and frequency patterns."
)

st.divider()


# --------------------------------------------------
# CHECK DATASET
# --------------------------------------------------

if st.session_state.get("dataset") is None:
    st.warning(
        "No dataset is loaded. Return to the Home page "
        "and load a dataset first."
    )
    st.stop()

df = st.session_state.dataset.copy()

classification = classify_variables(df)

numeric_columns = classification["numeric"]
categorical_columns = classification["categorical"]


# --------------------------------------------------
# NUMERIC DESCRIPTIVE STATISTICS
# --------------------------------------------------

st.header("1. Numeric Descriptive Statistics")

if numeric_columns:

    selected_numeric = st.multiselect(
        "Select numeric variables",
        options=numeric_columns,
        default=numeric_columns
    )

    if selected_numeric:

        stats = descriptive_statistics(
            df,
            columns=selected_numeric
        )

        st.dataframe(
            stats,
            use_container_width=True
        )

        st.download_button(
            "Download descriptive statistics",
            data=export_to_csv(stats),
            file_name="descriptive_statistics.csv",
            mime="text/csv"
        )

    else:
        st.info("Select at least one numeric variable.")

else:
    st.info("No numeric variables are available.")


# --------------------------------------------------
# NUMERIC VARIABLE DISTRIBUTIONS
# --------------------------------------------------

st.divider()

st.header("2. Distribution Analysis")

if numeric_columns:

    selected_variable = st.selectbox(
        "Select a numeric variable",
        numeric_columns,
        key="distribution_variable"
    )

    chart_type = st.radio(
        "Choose visualization",
        ["Histogram", "Boxplot"],
        horizontal=True
    )

    if chart_type == "Histogram":

        fig = create_histogram(
            df,
            column=selected_variable
        )

    else:

        fig = create_boxplot(
            df,
            y=selected_variable
        )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    observed = pd.to_numeric(
        df[selected_variable],
        errors="coerce"
    ).dropna()

    if not observed.empty:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Mean",
            f"{observed.mean():,.2f}"
        )

        col2.metric(
            "Median",
            f"{observed.median():,.2f}"
        )

        col3.metric(
            "Standard Deviation",
            f"{observed.std():,.2f}"
        )

        col4.metric(
            "Observed Values",
            f"{observed.count():,}"
        )

else:
    st.info("No numeric variables are available.")


# --------------------------------------------------
# CATEGORICAL FREQUENCY DISTRIBUTIONS
# --------------------------------------------------

st.divider()

st.header("3. Categorical Frequency Analysis")

if categorical_columns:

    selected_category = st.selectbox(
        "Select a categorical variable",
        categorical_columns,
        key="frequency_variable"
    )

    frequency_table = frequency_distribution(
        df,
        selected_category,
        include_missing=True
    )

    st.dataframe(
        frequency_table,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download frequency distribution",
        data=export_to_csv(frequency_table),
        file_name="frequency_distribution.csv",
        mime="text/csv"
    )

    st.subheader("Frequency Visualization")

    visualization = st.radio(
        "Choose chart type",
        ["Bar Chart", "Pie Chart", "Doughnut Chart"],
        horizontal=True
    )

    if visualization == "Bar Chart":

        fig = create_bar_chart(
            df,
            x=selected_category
        )

    elif visualization == "Pie Chart":

        fig = create_pie_chart(
            df,
            column=selected_category
        )

    else:

        fig = create_pie_chart(
            df,
            column=selected_category,
            hole=0.5
        )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info("No categorical variables are available.")


# --------------------------------------------------
# VARIABLE-LEVEL SUMMARY
# --------------------------------------------------

st.divider()

st.header("4. Variable-Level Summary")

variable_summary = pd.DataFrame({
    "Variable": df.columns,
    "Data Type": [str(df[col].dtype) for col in df.columns],
    "Unique Values": [df[col].nunique() for col in df.columns],
    "Missing Values": [df[col].isna().sum() for col in df.columns],
    "Missing Percentage": [
        round(df[col].isna().mean() * 100, 2)
        for col in df.columns
    ]
})

st.dataframe(
    variable_summary,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "Download variable summary",
    data=export_to_csv(variable_summary),
    file_name="variable_summary.csv",
    mime="text/csv"
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Descriptive Analysis | Research Analytics Platform"
)

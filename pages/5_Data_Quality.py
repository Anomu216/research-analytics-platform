
import streamlit as st
import pandas as pd

from modules.data_cleaning import (
    assess_missing_values,
    assess_duplicates,
    assess_data_types,
    standardize_column_names,
    handle_missing_values,
    remove_duplicates,
    generate_cleaning_summary
)

from modules.utilities import (
    calculate_missing_percentage,
    export_to_csv,
    export_to_excel
)


st.set_page_config(
    page_title="Data Quality | Research Analytics",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Data Quality Assessment")

st.markdown(
    "Assess data completeness, consistency, duplicates and variable types. "
    "Apply controlled cleaning operations while preserving the original data."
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


# --------------------------------------------------
# SESSION STATE FOR CLEANED DATA
# --------------------------------------------------

if "cleaned_dataset" not in st.session_state:
    st.session_state.cleaned_dataset = None

if "cleaning_log" not in st.session_state:
    st.session_state.cleaning_log = []


# --------------------------------------------------
# DATA QUALITY SUMMARY
# --------------------------------------------------

st.header("1. Data Quality Summary")

missing_count = int(df.isna().sum().sum())
duplicate_count = int(df.duplicated().sum())
total_cells = df.shape[0] * df.shape[1]

missing_percentage = (
    missing_count / total_cells * 100
    if total_cells > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Observations", f"{len(df):,}")
col2.metric("Variables", f"{len(df.columns):,}")
col3.metric("Missing Values", f"{missing_count:,}")
col4.metric("Duplicate Rows", f"{duplicate_count:,}")

st.caption(
    f"Missing cells represent {missing_percentage:.2f}% "
    "of all cells in the dataset."
)


# --------------------------------------------------
# MISSING DATA ASSESSMENT
# --------------------------------------------------

st.divider()

st.header("2. Missing Data Assessment")

missing_table = assess_missing_values(df)

st.dataframe(
    missing_table,
    use_container_width=True,
    hide_index=True
)

if missing_count > 0:

    st.warning(
        "Missing values have been detected. "
        "Review their pattern and potential implications "
        "before deciding how to handle them."
    )

else:

    st.success("No missing values detected.")

fig_data = calculate_missing_percentage(df)

fig_data = fig_data[
    fig_data["missing_count"] > 0
]

if not fig_data.empty:

    st.subheader("Missing Values by Variable")

    import plotly.express as px

    fig = px.bar(
        fig_data,
        x="variable",
        y="missing_percentage",
        title="Percentage of Missing Values by Variable",
        labels={
            "variable": "Variable",
            "missing_percentage": "Missing (%)"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# --------------------------------------------------
# DUPLICATE ASSESSMENT
# --------------------------------------------------

st.divider()

st.header("3. Duplicate Record Assessment")

duplicate_result = assess_duplicates(df)

st.metric(
    "Duplicate Records",
    f"{duplicate_result['count']:,}"
)

if duplicate_result["count"] > 0:

    st.warning(
        "Duplicate records were identified. "
        "Review them before removing any records."
    )

    with st.expander("View duplicate records"):

        st.dataframe(
            duplicate_result["records"],
            use_container_width=True,
            hide_index=True
        )

else:

    st.success("No duplicate records detected.")


# --------------------------------------------------
# DATA TYPE ASSESSMENT
# --------------------------------------------------

st.divider()

st.header("4. Variable Data Types")

type_table = assess_data_types(df)

st.dataframe(
    type_table,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# CONTROLLED DATA CLEANING
# --------------------------------------------------

st.divider()

st.header("5. Data Cleaning Operations")

st.info(
    "All cleaning operations are applied to a separate copy. "
    "The original uploaded dataset is not modified."
)


# Initialize a separate working copy.
if st.button("Create or reset working copy"):

    st.session_state.cleaned_dataset = df.copy()
    st.session_state.cleaning_log = []

    st.success("Working copy created or reset.")


if st.session_state.cleaned_dataset is None:

    st.info(
        "Create a working copy before applying cleaning operations."
    )

else:

    cleaned_df = st.session_state.cleaned_dataset.copy()

    st.subheader("Current Working Dataset")

    st.write(
        f"Rows: {len(cleaned_df):,} | "
        f"Columns: {len(cleaned_df.columns):,}"
    )

    # ----------------------------------------------
    # STANDARDIZE COLUMN NAMES
    # ----------------------------------------------

    with st.expander("Standardize column names"):

        st.write(
            "Convert column names to lowercase and replace "
            "spaces or special characters with underscores."
        )

        if st.button("Standardize column names"):

            try:

                before = cleaned_df.columns.tolist()

                cleaned_df = standardize_column_names(cleaned_df)

                st.session_state.cleaned_dataset = cleaned_df

                st.session_state.cleaning_log.append(
                    "Standardized column names."
                )

                st.success("Column names standardized.")

                st.write(
                    pd.DataFrame({
                        "Original": before,
                        "Standardized": cleaned_df.columns.tolist()
                    })
                )

                st.rerun()

            except Exception as e:
                st.error(f"Unable to standardize names: {e}")

    # ----------------------------------------------
    # HANDLE MISSING VALUES
    # ----------------------------------------------

    with st.expander("Handle missing values"):

        strategy = st.selectbox(
            "Select missing-value strategy",
            [
                "retain",
                "drop",
                "mean",
                "median",
                "mode"
            ],
            help=(
                "Retain preserves missing values. Drop removes "
                "rows with missing values in selected variables. "
                "Mean and median are restricted to numeric variables."
            )
        )

        selected_columns = st.multiselect(
            "Select variables",
            cleaned_df.columns.tolist(),
            default=cleaned_df.columns.tolist()
        )

        if strategy in ["mean", "median"]:

            selected_columns = [
                col for col in selected_columns
                if pd.api.types.is_numeric_dtype(cleaned_df[col])
            ]

            st.caption(
                "Only numeric variables are eligible for this strategy."
            )

        if st.button("Apply missing-value strategy"):

            try:

                updated_df = handle_missing_values(
                    cleaned_df,
                    strategy=strategy,
                    columns=selected_columns
                )

                st.session_state.cleaned_dataset = updated_df

                st.session_state.cleaning_log.append(
                    f"Applied '{strategy}' missing-value strategy "
                    f"to {len(selected_columns)} variable(s)."
                )

                st.success("Missing-value strategy applied.")

                st.rerun()

            except Exception as e:
                st.error(f"Unable to handle missing values: {e}")

    # ----------------------------------------------
    # REMOVE DUPLICATES
    # ----------------------------------------------

    with st.expander("Remove duplicate records"):

        st.write(
            "Remove repeated complete rows from the working dataset."
        )

        if st.button("Remove duplicates"):

            updated_df, removed_count = remove_duplicates(cleaned_df)

            st.session_state.cleaned_dataset = updated_df

            st.session_state.cleaning_log.append(
                f"Removed {removed_count} duplicate row(s)."
            )

            st.success(
                f"{removed_count} duplicate row(s) removed."
            )

            st.rerun()


    # ----------------------------------------------
    # CLEANING SUMMARY
    # ----------------------------------------------

    st.divider()

    st.subheader("Cleaning Summary")

    original_df = df
    current_df = st.session_state.cleaned_dataset

    summary = generate_cleaning_summary(
        original_df,
        current_df
    )

    summary_df = pd.DataFrame(
        list(summary.items()),
        columns=["Metric", "Value"]
    )

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )


    # ----------------------------------------------
    # CLEANING AUDIT LOG
    # ----------------------------------------------

    st.subheader("Cleaning Audit Log")

    if st.session_state.cleaning_log:

        for index, entry in enumerate(
            st.session_state.cleaning_log,
            start=1
        ):

            st.write(f"{index}. {entry}")

    else:

        st.caption("No cleaning operations have been performed.")


    # ----------------------------------------------
    # EXPORT CLEANED DATA
    # ----------------------------------------------

    st.divider()

    st.subheader("Export Processed Dataset")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download cleaned data (CSV)",
            data=export_to_csv(current_df),
            file_name="cleaned_research_data.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "Download cleaned data (Excel)",
            data=export_to_excel(current_df),
            file_name="cleaned_research_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Data Quality | Research Analytics Platform"
)


import streamlit as st
import pandas as pd

from modules.utilities import (
    export_to_csv,
    export_to_excel,
    get_dataset_summary
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Data Explorer | Research Analytics",
    page_icon="🔎",
    layout="wide"
)


# =====================================================
# 2. CHECK ACTIVE DATASET
# =====================================================

if st.session_state.get("dataset") is None:

    st.warning(
        "No dataset is loaded. Return to Home "
        "and load a dataset first."
    )

    st.stop()


df = st.session_state.dataset.copy()

summary = get_dataset_summary(df)


# =====================================================
# 3. PAGE HEADER
# =====================================================

st.markdown(
    """
    <div class="page-header">
        <div class="page-eyebrow">DATA MANAGEMENT</div>
        <div class="page-heading">Data Explorer</div>
        <div class="page-description">
            Search, filter, inspect and export individual
            records from your research dataset.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 4. DATASET INFORMATION
# =====================================================

st.markdown(
    f"**Active dataset:** {st.session_state.get('dataset_name', 'Unknown')}"
)

col1, col2, col3 = st.columns(3)

col1.metric("Total observations", f"{summary['observations']:,}")
col2.metric("Total variables", f"{summary['variables']:,}")
col3.metric("Missing values", f"{summary['missing_values']:,}")


# =====================================================
# 5. SEARCH
# =====================================================

st.divider()

st.subheader("Search records")

search_term = st.text_input(
    "Search across all variables",
    placeholder="Enter a county, identifier, value or keyword...",
    help="Search is case-insensitive and checks all columns."
)

filtered_df = df.copy()

if search_term.strip():

    search_mask = filtered_df.astype(str).apply(
        lambda column: column.str.contains(
            search_term.strip(),
            case=False,
            na=False,
            regex=False
        )
    ).any(axis=1)

    filtered_df = filtered_df.loc[search_mask].copy()


# =====================================================
# 6. FILTERS
# =====================================================

st.divider()

st.subheader("Filter records")

st.caption(
    "Apply filters to narrow down the records displayed below. "
    "Multiple filters are combined using AND logic."
)

categorical_columns = df.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()

numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()


# -----------------------------------------------
# CATEGORICAL FILTERS
# -----------------------------------------------

with st.expander("Categorical filters", expanded=True):

    if categorical_columns:

        selected_categories = st.multiselect(
            "Select categorical variables",
            categorical_columns,
            key="explorer_categories"
        )

        for column in selected_categories:

            available_values = (
                filtered_df[column]
                .dropna()
                .unique()
                .tolist()
            )

            available_values = sorted(
                available_values,
                key=lambda value: str(value).lower()
            )

            selected_values = st.multiselect(
                f"Values for {column}",
                available_values,
                key=f"explorer_filter_{column}"
            )

            include_missing = st.checkbox(
                f"Include missing values in {column}",
                value=False,
                key=f"explorer_missing_{column}"
            )

            if selected_values or include_missing:

                condition = filtered_df[column].isin(selected_values)

                if include_missing:
                    condition = condition | filtered_df[column].isna()

                filtered_df = filtered_df.loc[condition].copy()

    else:

        st.info("No categorical variables detected.")


# -----------------------------------------------
# NUMERIC FILTERS
# -----------------------------------------------

with st.expander("Numeric filters"):

    if numeric_columns:

        selected_numeric = st.multiselect(
            "Select numeric variables",
            numeric_columns,
            key="explorer_numeric"
        )

        for column in selected_numeric:

            numeric_series = pd.to_numeric(
                filtered_df[column],
                errors="coerce"
            ).dropna()

            if numeric_series.empty:

                st.info(
                    f"No observed numeric values available for {column}."
                )

                continue

            minimum = float(numeric_series.min())
            maximum = float(numeric_series.max())

            if minimum < maximum:

                selected_range = st.slider(
                    f"Range for {column}",
                    min_value=minimum,
                    max_value=maximum,
                    value=(minimum, maximum),
                    key=f"explorer_range_{column}"
                )

                filtered_df = filtered_df.loc[
                    pd.to_numeric(
                        filtered_df[column],
                        errors="coerce"
                    ).between(
                        selected_range[0],
                        selected_range[1]
                    )
                ].copy()

            else:

                st.caption(
                    f"{column} has only one observed value: {minimum}"
                )

    else:

        st.info("No numeric variables detected.")


# =====================================================
# 7. FILTER SUMMARY
# =====================================================

st.divider()

st.subheader("Filtered results")

total_records = len(df)
matching_records = len(filtered_df)
excluded_records = total_records - matching_records

col1, col2, col3 = st.columns(3)

col1.metric(
    "Matching records",
    f"{matching_records:,}"
)

col2.metric(
    "Excluded records",
    f"{excluded_records:,}"
)

col3.metric(
    "Matching percentage",
    f"{(matching_records / total_records * 100):.1f}%"
    if total_records > 0 else "0.0%"
)


# =====================================================
# 8. COLUMN SELECTION
# =====================================================

st.divider()

st.subheader("Variable selection")

selected_columns = st.multiselect(
    "Choose variables to display",
    options=df.columns.tolist(),
    default=df.columns.tolist(),
    key="explorer_display_columns"
)

if not selected_columns:

    st.warning("Select at least one variable.")

    st.stop()

display_df = filtered_df[selected_columns].copy()


# =====================================================
# 9. RECORD VIEWER
# =====================================================

st.divider()

st.subheader("Record viewer")

page_size = st.selectbox(
    "Records per page",
    options=[10, 20, 50, 100, 500],
    index=1,
    key="explorer_page_size"
)

total_display_records = len(display_df)

if total_display_records == 0:

    st.warning(
        "No records match the selected search and filters."
    )

else:

    total_pages = (
        total_display_records + page_size - 1
    ) // page_size

    page_number = st.number_input(
        "Page number",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key="explorer_page_number"
    )

    start_index = (page_number - 1) * page_size
    end_index = min(
        start_index + page_size,
        total_display_records
    )

    page_df = display_df.iloc[start_index:end_index]

    st.caption(
        f"Showing records {start_index + 1:,}–{end_index:,} "
        f"of {total_display_records:,}"
    )

    st.dataframe(
        page_df,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 10. EXPORT
# =====================================================

st.divider()

st.subheader("Export filtered records")

st.caption(
    "Exports contain the filtered records and selected variables. "
    "Missing values are preserved."
)

if total_display_records > 0:

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download CSV",
            data=export_to_csv(display_df),
            file_name="filtered_research_data.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "Download Excel",
            data=export_to_excel(display_df),
            file_name="filtered_research_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

else:

    st.info("No records are available for export.")


# =====================================================
# 11. FOOTER
# =====================================================

st.divider()

st.caption(
    "Research Analytics | Data Explorer"
)


import streamlit as st
import pandas as pd

from modules.statistics import (
    classify_variables,
    descriptive_statistics
)

from modules.visualizations import (
    create_bar_chart,
    create_histogram
)

from modules.utilities import (
    calculate_missing_percentage,
    get_dataset_summary
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Overview | Research Analytics",
    page_icon="📊",
    layout="wide"
)


# =====================================================
# 2. CHECK ACTIVE DATASET
# =====================================================

if st.session_state.get("dataset") is None:

    st.warning(
        "No dataset is currently loaded. "
        "Return to Home and load a dataset first."
    )

    st.stop()


df = st.session_state.dataset.copy()

summary = get_dataset_summary(df)

classification = classify_variables(df)

numeric_columns = classification["numeric"]
categorical_columns = classification["categorical"]
datetime_columns = classification["datetime"]


# =====================================================
# 3. PAGE HEADER
# =====================================================

st.markdown(
    """
    <div class="page-header">
        <div class="page-eyebrow">RESEARCH WORKSPACE</div>
        <div class="page-heading">Dataset Overview</div>
        <div class="page-description">
            Understand your dataset's structure, completeness,
            distributions and key characteristics.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 4. DATASET INFORMATION
# =====================================================

col1, col2 = st.columns([3, 1])

with col1:

    st.subheader(
        st.session_state.get("dataset_name", "Active Dataset")
    )

    st.caption(
        f"Data source: {st.session_state.get('data_source', 'Unknown')}"
    )

with col2:

    st.markdown(
        """
        <div class="dataset-status">
            <span class="status-dot"></span>
            DATASET ACTIVE
        </div>
        """,
        unsafe_allow_html=True
    )


st.divider()


# =====================================================
# 5. KEY DATASET INDICATORS
# =====================================================

st.subheader("Dataset at a glance")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Observations",
        f"{summary['observations']:,}"
    )

with col2:

    st.metric(
        "Variables",
        f"{summary['variables']:,}"
    )

with col3:

    st.metric(
        "Missing Values",
        f"{summary['missing_values']:,}"
    )

with col4:

    st.metric(
        "Duplicate Records",
        f"{summary['duplicate_rows']:,}"
    )


# =====================================================
# 6. VARIABLE CLASSIFICATION
# =====================================================

st.divider()

st.subheader("Variable classification")

st.caption(
    "Distribution of variables according to their detected data types."
)

col1, col2, col3 = st.columns(3)

with col1:

    with st.container(border=True):

        st.markdown("**Numeric Variables**")

        st.metric(
            "Total",
            len(numeric_columns)
        )

        st.caption("Quantitative variables")

with col2:

    with st.container(border=True):

        st.markdown("**Categorical Variables**")

        st.metric(
            "Total",
            len(categorical_columns)
        )

        st.caption("Qualitative variables")

with col3:

    with st.container(border=True):

        st.markdown("**Datetime Variables**")

        st.metric(
            "Total",
            len(datetime_columns)
        )

        st.caption("Date and time variables")


with st.expander("Explore classified variables"):

    tab1, tab2, tab3 = st.tabs(
        ["Numeric", "Categorical", "Datetime"]
    )

    with tab1:

        st.write(numeric_columns)

    with tab2:

        st.write(categorical_columns)

    with tab3:

        st.write(datetime_columns)


# =====================================================
# 7. MISSING DATA ASSESSMENT
# =====================================================

st.divider()

st.subheader("Data completeness")

st.caption(
    "Examine the extent of missing information across variables."
)

missing_data = calculate_missing_percentage(df)

missing_data = missing_data.sort_values(
    "missing_percentage",
    ascending=False
)

missing_variables = missing_data[
    missing_data["missing_count"] > 0
]

if missing_variables.empty:

    st.success("No missing values detected.")

else:

    col1, col2 = st.columns([1, 2])

    with col1:

        st.metric(
            "Variables with missing data",
            len(missing_variables)
        )

        st.metric(
            "Total missing cells",
            summary["missing_values"]
        )

    with col2:

        st.dataframe(
            missing_variables,
            use_container_width=True,
            hide_index=True
        )

    import plotly.express as px

    missing_fig = px.bar(
        missing_variables,
        x="variable",
        y="missing_percentage",
        title="Missing values by variable",
        labels={
            "variable": "Variable",
            "missing_percentage": "Missing (%)"
        },
        text_auto=".1f"
    )

    missing_fig.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        missing_fig,
        use_container_width=True
    )


# =====================================================
# 8. DESCRIPTIVE STATISTICS
# =====================================================

st.divider()

st.subheader("Descriptive statistics")

st.caption(
    "Summary measures for the numeric variables in your dataset."
)

if numeric_columns:

    selected_variables = st.multiselect(
        "Select variables to summarize",
        numeric_columns,
        default=numeric_columns
    )

    if selected_variables:

        statistics = descriptive_statistics(
            df,
            columns=selected_variables
        )

        st.dataframe(
            statistics,
            use_container_width=True
        )

        csv_data = statistics.to_csv(
            index=True
        ).encode("utf-8-sig")

        st.download_button(
            "Download descriptive statistics",
            data=csv_data,
            file_name="overview_descriptive_statistics.csv",
            mime="text/csv"
        )

    else:

        st.info("Select at least one numeric variable.")

else:

    st.info("No numeric variables available.")


# =====================================================
# 9. DATASET VISUALIZATIONS
# =====================================================

st.divider()

st.subheader("Explore variable distributions")

chart_col1, chart_col2 = st.columns(2)


# -----------------------------------------------
# CATEGORICAL DISTRIBUTION
# -----------------------------------------------

with chart_col1:

    st.markdown("**Categorical distribution**")

    if categorical_columns:

        selected_category = st.selectbox(
            "Select categorical variable",
            categorical_columns,
            key="overview_category"
        )

        fig = create_bar_chart(
            df,
            x=selected_category
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("No categorical variables available.")


# -----------------------------------------------
# NUMERIC DISTRIBUTION
# -----------------------------------------------

with chart_col2:

    st.markdown("**Numeric distribution**")

    if numeric_columns:

        selected_numeric = st.selectbox(
            "Select numeric variable",
            numeric_columns,
            key="overview_numeric"
        )

        fig = create_histogram(
            df,
            column=selected_numeric
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("No numeric variables available.")


# =====================================================
# 10. DATASET PREVIEW
# =====================================================

st.divider()

st.subheader("Dataset preview")

st.caption(
    "A preview of the first 10 observations."
)

st.dataframe(
    df.head(10),
    use_container_width=True,
    hide_index=True
)


# =====================================================
# 11. FOOTER
# =====================================================

st.divider()

st.caption(
    "Research Analytics | Dataset Overview"
)

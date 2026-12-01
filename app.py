
import html
from pathlib import Path

import streamlit as st

from config import (
    APP_NAME,
    APP_VERSION,
    DEMO_DATASETS,
    MAX_UPLOAD_SIZE_MB,
    MAX_PREVIEW_ROWS,
)

from modules.data_loader import (
    load_csv,
    load_excel,
    load_uploaded_data,
    profile_dataset,
    validate_dataset,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM CSS
# ============================================================

def load_css():
    """Load the application's custom stylesheet."""

    css_path = Path(__file__).resolve().parent / "assets" / "styles.css"

    if css_path.exists():
        with open(css_path, "r", encoding="utf-8") as css_file:
            st.markdown(
                f"<style>{css_file.read()}</style>",
                unsafe_allow_html=True,
            )


load_css()


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state():
    """Initialize application session variables."""

    defaults = {
        "dataset": None,
        "dataset_name": None,
        "data_source": None,
        "cleaned_dataset": None,
        "cleaning_log": [],
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_session_state()


# ============================================================
# DATASET MANAGEMENT
# ============================================================

def set_dataset(df, name, source):
    """
    Set the active dataset.

    The original dataset is preserved separately from
    the cleaning session.
    """

    if df is None:
        st.session_state.dataset = None
        st.session_state.dataset_name = None
        st.session_state.data_source = None
        st.session_state.cleaned_dataset = None
        st.session_state.cleaning_log = []
        return

    validate_dataset(df)

    st.session_state.dataset = df.copy(deep=True)
    st.session_state.dataset_name = name
    st.session_state.data_source = source

    # Reset previous cleaning session
    st.session_state.cleaned_dataset = None
    st.session_state.cleaning_log = []


def load_builtin_dataset(dataset_name):
    """Load a selected built-in demonstration dataset."""

    dataset_details = DEMO_DATASETS[dataset_name]
    dataset_path = dataset_details["path"]

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"The dataset file could not be found: {dataset_path}"
        )

    file_extension = dataset_path.suffix.lower()

    if file_extension == ".csv":
        df = load_csv(dataset_path)

    elif file_extension in [".xlsx", ".xls"]:
        df = load_excel(dataset_path)

    else:
        raise ValueError(
            f"Unsupported demonstration dataset format: {file_extension}"
        )

    validate_dataset(df)

    set_dataset(
        df=df,
        name=dataset_name,
        source="Built-in demonstration dataset",
    )


def load_user_upload(uploaded_file):
    """Load a user-uploaded dataset."""

    df = load_uploaded_data(uploaded_file)

    validate_dataset(df)

    set_dataset(
        df=df,
        name=uploaded_file.name,
        source="User-uploaded dataset",
    )


# ============================================================
# SIDEBAR BRANDING
# ============================================================

def render_sidebar_branding():

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">RA</div>
            <div>
                <div class="sidebar-title">Research Analytics</div>
                <div class="sidebar-subtitle">
                    Research Intelligence Platform
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(
        f"""
        <div class="sidebar-version">
            Version {APP_VERSION}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

def render_navigation():

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Navigation")

    st.sidebar.page_link(
        "app.py",
        label="Home",
        icon="🏠",
    )

    st.sidebar.page_link(
        "pages/1_Overview.py",
        label="Overview",
        icon="📊",
    )

    st.sidebar.page_link(
        "pages/2_Data_Explorer.py",
        label="Data Explorer",
        icon="🔎",
    )

    st.sidebar.page_link(
        "pages/3_Descriptive_Analysis.py",
        label="Descriptive Analysis",
        icon="📈",
    )

    st.sidebar.page_link(
        "pages/4_Statistical_Analysis.py",
        label="Statistical Analysis",
        icon="🧪",
    )

    st.sidebar.page_link(
        "pages/5_Data_Quality.py",
        label="Data Quality",
        icon="🛡️",
    )


# ============================================================
# SIDEBAR DATASET MANAGEMENT
# ============================================================

def render_dataset_controls():

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Data Management")

    st.sidebar.caption(
        "Load a built-in demonstration dataset or upload your own."
    )

    # --------------------------------------------------------
    # BUILT-IN DATASETS
    # --------------------------------------------------------

    st.sidebar.markdown("**Built-in datasets**")

    for dataset_name, details in DEMO_DATASETS.items():

        if st.sidebar.button(
            f"Load {dataset_name}",
            key=f"load_demo_{dataset_name}",
            use_container_width=True,
        ):

            try:
                load_builtin_dataset(dataset_name)

                st.rerun()

            except Exception as error:

                st.sidebar.error(
                    f"Unable to load dataset: {error}"
                )

    # --------------------------------------------------------
    # USER UPLOAD
    # --------------------------------------------------------

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Upload your own dataset**")

    uploaded_file = st.sidebar.file_uploader(
        "Choose a CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help=f"Maximum file size: {MAX_UPLOAD_SIZE_MB} MB",
        key="dataset_uploader",
    )

    if uploaded_file is not None:

        if st.sidebar.button(
            "Load uploaded dataset",
            use_container_width=True,
            type="primary",
            key="load_uploaded_dataset",
        ):

            try:
                load_user_upload(uploaded_file)
                st.rerun()

            except Exception as error:

                st.sidebar.error(
                    f"Unable to load uploaded file: {error}"
                )

    # --------------------------------------------------------
    # ACTIVE DATASET
    # --------------------------------------------------------

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Active Dataset")

    if st.session_state.dataset is not None:

        dataset_name = html.escape(
            str(st.session_state.dataset_name)
        )

        data_source = html.escape(
            str(st.session_state.data_source)
        )

        rows = len(st.session_state.dataset)
        columns = st.session_state.dataset.shape[1]

        st.sidebar.markdown(
            f"""
            <div class="active-dataset-card">
                <div class="dataset-status">
                    <span class="status-dot"></span>
                    Dataset loaded
                </div>
                <div style="font-weight:600; margin-top:8px;">
                    {dataset_name}
                </div>
                <div style="font-size:12px; margin-top:5px;">
                    {rows:,} records · {columns} variables
                </div>
                <div style="font-size:11px; margin-top:5px;">
                    {data_source}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.sidebar.button(
            "Clear active dataset",
            use_container_width=True,
            key="clear_dataset",
        ):

            set_dataset(None, None, None)
            st.rerun()

    else:

        st.sidebar.info("No dataset currently loaded.")


# ============================================================
# RENDER SIDEBAR
# ============================================================

render_sidebar_branding()
render_navigation()
render_dataset_controls()


# ============================================================
# HOME PAGE HEADER
# ============================================================

def render_home_header():

    # Keep the HTML elements together without blank lines
    # that could cause Markdown to interpret them as code.

    st.markdown(
        """
        <div class="home-hero">
            <div class="hero-eyebrow">RESEARCH INTELLIGENCE PLATFORM</div><div class="hero-title">Research Analytics</div><div class="hero-description">Explore, understand and analyse research data through an integrated statistical analytics platform.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# EMPTY STATE
# ============================================================

def render_empty_state():

    st.markdown("## Welcome to Research Analytics")

    st.write(
        """
        Start by loading one of the built-in demonstration datasets
        or uploading your own research dataset.
        """
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    # --------------------------------------------------------
    # BUILT-IN DATASETS
    # --------------------------------------------------------

    with col1:

        st.markdown("### Built-in demonstration datasets")

        for dataset_name, details in DEMO_DATASETS.items():

            dataset_exists = details["path"].exists()

            st.markdown(f"**{dataset_name}**")
            st.caption(details["description"])

            if dataset_exists:

                if st.button(
                    f"Load {dataset_name}",
                    key=f"home_load_{dataset_name}",
                    use_container_width=True,
                ):

                    try:
                        load_builtin_dataset(dataset_name)
                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to load dataset: {error}"
                        )

            else:

                st.warning(
                    "Dataset file not found. "
                    "Check the data/demo folder."
                )

            st.markdown("---")

    # --------------------------------------------------------
    # UPLOAD INFORMATION
    # --------------------------------------------------------

    with col2:

        st.markdown("### Upload your own dataset")

        st.write(
            """
            Upload a research dataset in CSV or Excel format.
            The platform will automatically profile the dataset
            and make it available across the analytical modules.
            """
        )

        st.info("Supported formats: CSV, XLSX and XLS.")

        st.write(
            f"Maximum upload size: {MAX_UPLOAD_SIZE_MB} MB"
        )

    # --------------------------------------------------------
    # ANALYTICAL MODULES
    # --------------------------------------------------------

    st.markdown("---")
    st.markdown("### Analytical modules")

    module_columns = st.columns(3)

    modules = [
        ("📊", "Overview", "Explore dataset characteristics."),
        ("🔎", "Data Explorer", "Filter and inspect observations."),
        ("📈", "Descriptive Analysis", "Summarise research variables."),
        ("🧪", "Statistical Analysis", "Perform statistical tests."),
        ("🛡️", "Data Quality", "Assess data completeness and quality."),
    ]

    for index, (icon, title, description) in enumerate(modules):

        with module_columns[index % 3]:

            st.markdown(
                f"""
                <div class="active-dataset-card">
                    <div style="font-size:24px;">{icon}</div>
                    <div style="font-weight:600; margin-top:8px;">
                        {title}
                    </div>
                    <div style="font-size:13px; margin-top:5px;">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# DATASET SUMMARY
# ============================================================

def render_dataset_summary(df):

    profile = profile_dataset(df)

    st.markdown("## Active Dataset")

    st.caption(
        f"Currently analysing: {st.session_state.dataset_name}"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Observations",
            f"{profile['rows']:,}",
        )

    with col2:
        st.metric(
            "Variables",
            f"{profile['columns']:,}",
        )

    with col3:
        st.metric(
            "Missing Values",
            f"{profile['missing_values']:,}",
        )

    with col4:
        st.metric(
            "Duplicate Rows",
            f"{profile['duplicate_rows']:,}",
        )

    st.markdown("---")
    st.markdown("### Dataset Preview")

    st.dataframe(
        df.head(MAX_PREVIEW_ROWS),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        f"Showing up to {min(len(df), MAX_PREVIEW_ROWS):,} "
        f"of {len(df):,} observations."
    )


# ============================================================
# VARIABLE CLASSIFICATION
# ============================================================

def render_variable_classification(df):

    st.markdown("### Variable Classification")

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    datetime_columns = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Numeric Variables",
            len(numeric_columns),
        )

    with col2:
        st.metric(
            "Categorical Variables",
            len(categorical_columns),
        )

    with col3:
        st.metric(
            "Date/Time Variables",
            len(datetime_columns),
        )

    tab1, tab2, tab3 = st.tabs(
        [
            "Numeric",
            "Categorical",
            "Date/Time",
        ]
    )

    with tab1:

        if numeric_columns:
            st.write(numeric_columns)
        else:
            st.info("No numeric variables identified.")

    with tab2:

        if categorical_columns:
            st.write(categorical_columns)
        else:
            st.info("No categorical variables identified.")

    with tab3:

        if datetime_columns:
            st.write(datetime_columns)
        else:
            st.info("No date/time variables identified.")


# ============================================================
# QUICK NAVIGATION
# ============================================================

def render_quick_navigation():

    st.markdown("---")
    st.markdown("### Continue your analysis")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.page_link(
            "pages/1_Overview.py",
            label="Dataset Overview",
            icon="📊",
            use_container_width=True,
        )

    with col2:
        st.page_link(
            "pages/2_Data_Explorer.py",
            label="Explore Data",
            icon="🔎",
            use_container_width=True,
        )

    with col3:
        st.page_link(
            "pages/3_Descriptive_Analysis.py",
            label="Descriptive Analysis",
            icon="📈",
            use_container_width=True,
        )


# ============================================================
# APPLICATION FOOTER
# ============================================================

def render_footer():

    st.markdown(
        """
        <div class="app-footer">
            Research Analytics Platform
            <br>
            Research data exploration, statistical analysis
            and visualization.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    render_home_header()

    if st.session_state.dataset is None:

        render_empty_state()

    else:

        df = st.session_state.dataset

        render_dataset_summary(df)

        render_variable_classification(df)

        render_quick_navigation()

    render_footer()


main()

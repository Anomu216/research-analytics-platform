
from pathlib import Path

# ============================================================
# PROJECT DIRECTORIES
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DEMO_DATA_DIR = DATA_DIR / "demo"

ASSETS_DIR = BASE_DIR / "assets"
PAGES_DIR = BASE_DIR / "pages"
MODULES_DIR = BASE_DIR / "modules"


# ============================================================
# APPLICATION INFORMATION
# ============================================================

APP_NAME = "Research Analytics"
APP_VERSION = "1.0.0"

APP_DESCRIPTION = (
    "An interactive platform for research data exploration, "
    "statistical analysis and visualization."
)


# ============================================================
# DATASET CONFIGURATION
# ============================================================

# Existing EMTCT demonstration dataset
DEMO_DATASET = DEMO_DATA_DIR / "emtct_2025.csv"

# Additional demonstration datasets
SYNTHETIC_HEALTH_CSV = (
    DEMO_DATA_DIR / "synthetic_outpatient_health_dataset.csv"
)

SYNTHETIC_HEALTH_EXCEL = (
    DEMO_DATA_DIR / "synthetic_outpatient_health_dataset.xlsx"
)

# Available built-in datasets
DEMO_DATASETS = {
    "EMTCT 2025 Dataset": {
        "path": DEMO_DATASET,
        "description": (
            "Kenya county-level EMTCT programme data for 2025."
        ),
        "format": "CSV",
    },

    "Synthetic Outpatient Health Dataset (CSV)": {
        "path": SYNTHETIC_HEALTH_CSV,
        "description": (
            "Synthetic outpatient records containing demographics, "
            "clinical measurements, diagnoses and treatment information."
        ),
        "format": "CSV",
    },

    "Synthetic Outpatient Health Dataset (Excel)": {
        "path": SYNTHETIC_HEALTH_EXCEL,
        "description": (
            "Synthetic outpatient records in Excel format, "
            "including a separate data dictionary."
        ),
        "format": "Excel",
    },
}


# ============================================================
# FILE UPLOAD CONFIGURATION
# ============================================================

SUPPORTED_EXTENSIONS = ["csv", "xlsx", "xls"]
MAX_UPLOAD_SIZE_MB = 200

DEFAULT_ENCODING = "utf-8"


# ============================================================
# DATA DISPLAY CONFIGURATION
# ============================================================

DEFAULT_PAGE_SIZE = 20
MAX_PREVIEW_ROWS = 100

MISSING_VALUE_LABEL = "Missing"


# ============================================================
# VISUALIZATION CONFIGURATION
# ============================================================

DEFAULT_CHART_HEIGHT = 450
DEFAULT_CHART_TEMPLATE = "plotly_white"


# ============================================================
# APPLICATION VALIDATION
# ============================================================

def validate_demo_datasets():
    """
    Check whether all configured demonstration datasets exist.

    Returns
    -------
    dict
        Dataset names and their availability status.
    """

    return {
        name: details["path"].exists()
        for name, details in DEMO_DATASETS.items()
    }

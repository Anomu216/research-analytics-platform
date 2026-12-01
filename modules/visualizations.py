
import pandas as pd
import plotly.express as px

from config import DEFAULT_CHART_HEIGHT, DEFAULT_CHART_TEMPLATE


def apply_chart_layout(fig, title=None, height=None):
    """Apply consistent formatting to a Plotly figure."""
    fig.update_layout(
        title=title,
        template=DEFAULT_CHART_TEMPLATE,
        height=height or DEFAULT_CHART_HEIGHT,
        margin=dict(l=40, r=30, t=70, b=40),
        font=dict(size=12),
        hovermode="closest"
    )
    return fig


def create_bar_chart(
    df,
    x,
    y=None,
    color=None,
    title=None,
    orientation="v"
):
    """Create a bar chart or category frequency chart."""
    if x not in df.columns:
        raise ValueError(f"Column '{x}' was not found.")

    if y is None:
        counts = (
            df[x]
            .value_counts(dropna=False)
            .rename_axis(x)
            .reset_index(name="count")
        )

        fig = px.bar(
            counts,
            x="count" if orientation == "h" else x,
            y=x if orientation == "h" else "count",
            orientation=orientation,
            title=title or f"Frequency distribution of {x}"
        )
    else:
        if y not in df.columns:
            raise ValueError(f"Column '{y}' was not found.")

        fig = px.bar(
            df,
            x=x,
            y=y,
            color=color,
            orientation=orientation,
            title=title or f"{y} by {x}"
        )

    return apply_chart_layout(fig, title)


def create_histogram(
    df,
    column,
    color=None,
    title=None,
    nbins=None
):
    """Create a histogram for a numeric variable."""
    if column not in df.columns:
        raise ValueError(f"Column '{column}' was not found.")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"'{column}' must be numeric.")

    fig = px.histogram(
        df,
        x=column,
        color=color,
        nbins=nbins,
        title=title or f"Distribution of {column}"
    )

    return apply_chart_layout(fig, title)


def create_boxplot(
    df,
    y,
    x=None,
    color=None,
    title=None
):
    """Create a boxplot for examining distributions and outliers."""
    if y not in df.columns:
        raise ValueError(f"Column '{y}' was not found.")

    fig = px.box(
        df,
        x=x,
        y=y,
        color=color,
        points="outliers",
        title=title or f"Boxplot of {y}"
    )

    return apply_chart_layout(fig, title)


def create_scatterplot(
    df,
    x,
    y,
    color=None,
    size=None,
    title=None,
    trendline=None
):
    """Create a scatterplot for examining relationships."""
    for column in [x, y]:
        if column not in df.columns:
            raise ValueError(f"Column '{column}' was not found.")

    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        size=size,
        trendline=trendline,
        title=title or f"{y} versus {x}"
    )

    return apply_chart_layout(fig, title)


def create_line_chart(
    df,
    x,
    y,
    color=None,
    title=None
):
    """Create a line chart for trends over an ordered variable."""
    for column in [x, y]:
        if column not in df.columns:
            raise ValueError(f"Column '{column}' was not found.")

    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        markers=True,
        title=title or f"{y} over {x}"
    )

    return apply_chart_layout(fig, title)


def create_correlation_heatmap(
    df,
    columns=None,
    method="pearson",
    title=None
):
    """Create a correlation heatmap for numeric variables."""
    if method not in ["pearson", "spearman", "kendall"]:
        raise ValueError("Unsupported correlation method.")

    if columns is not None:
        missing = [col for col in columns if col not in df.columns]
        if missing:
            raise ValueError(f"Columns not found: {missing}")

        data = df[columns]
    else:
        data = df.select_dtypes(include="number")

    if data.shape[1] < 2:
        raise ValueError(
            "At least two numeric variables are required."
        )

    correlation = data.corr(method=method)

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
        title=title or f"{method.title()} correlation matrix"
    )

    return apply_chart_layout(fig, title)


def create_pie_chart(
    df,
    column,
    title=None,
    hole=0
):
    """Create a pie or doughnut chart for categorical data."""
    if column not in df.columns:
        raise ValueError(f"Column '{column}' was not found.")

    counts = (
        df[column]
        .value_counts(dropna=False)
        .rename_axis(column)
        .reset_index(name="count")
    )

    counts[column] = counts[column].astype(str)

    fig = px.pie(
        counts,
        names=column,
        values="count",
        hole=hole,
        title=title or f"Distribution of {column}"
    )

    return apply_chart_layout(fig, title)

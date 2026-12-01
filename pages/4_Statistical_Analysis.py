
import streamlit as st
import pandas as pd

from modules.statistics import (
    classify_variables,
    correlation_matrix,
    normality_test,
    independent_t_test,
    mann_whitney_test,
    chi_square_test
)

from modules.visualizations import create_correlation_heatmap


st.set_page_config(
    page_title="Statistical Analysis | Research Analytics",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 Statistical Analysis")

st.markdown(
    "Perform statistical tests and explore relationships "
    "between variables in your research dataset."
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
# HELPER FUNCTION
# --------------------------------------------------

def display_test_result(result, title):
    """Display a statistical test result."""
    st.subheader(title)

    if isinstance(result, dict):

        for key, value in result.items():

            if isinstance(value, pd.DataFrame):
                st.write(f"**{key.replace('_', ' ').title()}**")
                st.dataframe(value, use_container_width=True)

            else:
                st.write(
                    f"**{key.replace('_', ' ').title()}:** {value}"
                )

    elif isinstance(result, pd.DataFrame):
        st.dataframe(result, use_container_width=True)

    else:
        st.write(result)


# --------------------------------------------------
# 1. CORRELATION ANALYSIS
# --------------------------------------------------

st.header("1. Correlation Analysis")

st.write(
    "Examine the strength and direction of relationships "
    "between numeric variables."
)

if len(numeric_columns) >= 2:

    selected_variables = st.multiselect(
        "Select numeric variables",
        options=numeric_columns,
        default=numeric_columns[:min(5, len(numeric_columns))]
    )

    correlation_method = st.selectbox(
        "Correlation method",
        ["pearson", "spearman", "kendall"]
    )

    if len(selected_variables) >= 2:

        if st.button("Calculate correlation", key="correlation_button"):

            try:
                correlation = correlation_matrix(
                    df,
                    columns=selected_variables,
                    method=correlation_method
                )

                st.subheader("Correlation Matrix")

                st.dataframe(
                    correlation,
                    use_container_width=True
                )

                fig = create_correlation_heatmap(
                    df,
                    columns=selected_variables,
                    method=correlation_method
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            except Exception as e:
                st.error(f"Correlation analysis failed: {e}")

    else:
        st.info("Select at least two numeric variables.")

else:
    st.info("At least two numeric variables are required.")


# --------------------------------------------------
# 2. NORMALITY TEST
# --------------------------------------------------

st.divider()

st.header("2. Normality Test")

st.write(
    "The Shapiro–Wilk test evaluates evidence against "
    "the null hypothesis that the sampled data are normally distributed."
)

if numeric_columns:

    normality_variable = st.selectbox(
        "Select numeric variable",
        numeric_columns,
        key="normality_variable"
    )

    if st.button("Run normality test"):

        try:
            result = normality_test(
                df[normality_variable]
            )

            display_test_result(
                result,
                "Shapiro–Wilk Test Results"
            )

            if isinstance(result, dict) and "p_value" in result:

                if result["p_value"] < 0.05:
                    st.warning(
                        "The test provides evidence against normality "
                        "at the 5% significance level."
                    )
                else:
                    st.info(
                        "The test does not provide sufficient evidence "
                        "against normality at the 5% significance level."
                    )

        except Exception as e:
            st.error(f"Normality test failed: {e}")

else:
    st.info("No numeric variables are available.")


# --------------------------------------------------
# 3. INDEPENDENT SAMPLES T-TEST
# --------------------------------------------------

st.divider()

st.header("3. Independent Samples t-Test")

st.write(
    "Compare the means of a numeric outcome between two independent groups. "
    "Welch's t-test is used by default because it does not assume equal "
    "group variances."
)

if numeric_columns and categorical_columns:

    t_outcome = st.selectbox(
        "Select numeric outcome",
        numeric_columns,
        key="t_outcome"
    )

    t_group = st.selectbox(
        "Select grouping variable",
        categorical_columns,
        key="t_group"
    )

    t_equal_var = st.checkbox(
        "Assume equal variances (classical Student's t-test)",
        value=False
    )

    if st.button("Run independent samples t-test"):

        try:
            result = independent_t_test(
                df,
                outcome=t_outcome,
                group=t_group,
                equal_var=t_equal_var
            )

            display_test_result(
                result,
                "Independent Samples t-Test Results"
            )

        except Exception as e:
            st.error(f"t-Test failed: {e}")

else:
    st.info(
        "This test requires at least one numeric and one categorical variable."
    )


# --------------------------------------------------
# 4. MANN-WHITNEY U TEST
# --------------------------------------------------

st.divider()

st.header("4. Mann–Whitney U Test")

st.write(
    "A non-parametric test for comparing two independent groups. "
    "It evaluates differences in the distributions of the outcome."
)

if numeric_columns and categorical_columns:

    mw_outcome = st.selectbox(
        "Select numeric outcome",
        numeric_columns,
        key="mw_outcome"
    )

    mw_group = st.selectbox(
        "Select grouping variable",
        categorical_columns,
        key="mw_group"
    )

    if st.button("Run Mann–Whitney U test"):

        try:
            result = mann_whitney_test(
                df,
                outcome=mw_outcome,
                group=mw_group
            )

            display_test_result(
                result,
                "Mann–Whitney U Test Results"
            )

        except Exception as e:
            st.error(f"Mann–Whitney test failed: {e}")

else:
    st.info(
        "This test requires at least one numeric and one categorical variable."
    )


# --------------------------------------------------
# 5. CHI-SQUARE TEST
# --------------------------------------------------

st.divider()

st.header("5. Chi-Square Test of Independence")

st.write(
    "Assess whether two categorical variables are statistically associated."
)

if len(categorical_columns) >= 2:

    chi_variable1 = st.selectbox(
        "Select first categorical variable",
        categorical_columns,
        key="chi_variable1"
    )

    chi_variable2 = st.selectbox(
        "Select second categorical variable",
        categorical_columns,
        key="chi_variable2"
    )

    if chi_variable1 != chi_variable2:

        if st.button("Run chi-square test"):

            try:
                result = chi_square_test(
                    df,
                    variable1=chi_variable1,
                    variable2=chi_variable2
                )

                display_test_result(
                    result,
                    "Chi-Square Test Results"
                )

            except Exception as e:
                st.error(f"Chi-square test failed: {e}")

    else:
        st.warning("Select two different categorical variables.")

else:
    st.info(
        "At least two categorical variables are required for this test."
    )


# --------------------------------------------------
# STATISTICAL INTERPRETATION NOTE
# --------------------------------------------------

st.divider()

st.subheader("Important Statistical Considerations")

st.markdown(
    """
    - **Correlation:** Association does not establish causation.
    - **Normality:** A non-significant Shapiro–Wilk result does not prove
      that data are normally distributed.
    - **Independent t-test:** Requires independent observations and an
      appropriate outcome scale; assess distributional assumptions.
    - **Mann–Whitney U:** Tests distributions, not automatically differences
      in medians.
    - **Chi-square:** Check expected cell counts and independence of
      observations. Sparse tables may require an alternative test.
    
    Interpret p-values alongside effect sizes, confidence intervals,
    sample sizes and the study design.
    """
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Statistical Analysis | Research Analytics Platform"
)

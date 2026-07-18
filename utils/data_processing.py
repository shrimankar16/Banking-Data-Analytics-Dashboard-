"""
utils/data_processing.py
------------------------
Data loading, cleaning, and feature engineering for the Banking Dashboard.
"""

import pandas as pd
import streamlit as st


# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------

@st.cache_data
def load_data(path: str = "data/bank_data.csv") -> pd.DataFrame:
    """Load the banking CSV and run all cleaning + enrichment steps."""
    df = pd.read_csv(path)
    df = clean_data(df)
    df = add_derived_columns(df)
    return df


# ---------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Basic cleaning:
    - Drop fully-duplicate rows
    - Strip whitespace from string columns
    - Clip numeric columns to expected ranges
    """
    df = df.drop_duplicates()

    # Strip whitespace from object columns
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # Clip to realistic ranges
    df["Credit_Score"] = df["Credit_Score"].clip(300, 900)
    df["Age"] = df["Age"].clip(18, 100)
    df["Income"] = df["Income"].clip(0)
    df["Account_Balance"] = df["Account_Balance"].clip(0)
    df["Transaction_Amount"] = df["Transaction_Amount"].clip(0)

    return df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Feature Engineering
# ---------------------------------------------------------------------------

AGE_BINS   = [17, 25, 40, 60, 120]
AGE_LABELS = ["18–25", "26–40", "41–60", "61+"]

BALANCE_BINS   = [0, 100_000, 500_000, float("inf")]
BALANCE_LABELS = ["Low (<1L)", "Medium (1L–5L)", "High (>5L)"]


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add Age_Group and Balance_Category columns."""

    df["Age_Group"] = pd.cut(
        df["Age"],
        bins=AGE_BINS,
        labels=AGE_LABELS,
        right=True,
    )

    df["Balance_Category"] = pd.cut(
        df["Account_Balance"],
        bins=BALANCE_BINS,
        labels=BALANCE_LABELS,
        right=True,
    )

    return df


# ---------------------------------------------------------------------------
# KPI Helpers
# ---------------------------------------------------------------------------

def compute_kpis(df: pd.DataFrame) -> dict:
    """Return a dict of top-level KPI values for the filtered dataset."""
    total_customers = len(df)
    total_deposits  = df["Account_Balance"].sum()
    avg_credit      = df["Credit_Score"].mean() if total_customers else 0
    approved        = (df["Loan_Status"] == "Approved").sum()
    loan_rate       = (approved / total_customers * 100) if total_customers else 0

    return {
        "total_customers": total_customers,
        "total_deposits":  total_deposits,
        "avg_credit_score": avg_credit,
        "loan_approval_rate": loan_rate,
    }


# ---------------------------------------------------------------------------
# Filter Helper
# ---------------------------------------------------------------------------

def apply_filters(
    df: pd.DataFrame,
    age_range: tuple,
    genders: list,
    city: str,
    account_type: str,
    loan_status: str,
) -> pd.DataFrame:
    """
    Apply sidebar filters and return the filtered DataFrame.
    All 'All' sentinel values mean "no filter on that dimension".
    """
    mask = (
        (df["Age"] >= age_range[0]) &
        (df["Age"] <= age_range[1])
    )

    if genders:
        mask &= df["Gender"].isin(genders)

    if city != "All":
        mask &= df["City"] == city

    if account_type != "All":
        mask &= df["Account_Type"] == account_type

    if loan_status != "All":
        mask &= df["Loan_Status"] == loan_status

    return df[mask].reset_index(drop=True)

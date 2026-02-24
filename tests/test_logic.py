import pandas as pd

from src.logic import (
    categorize_transactions,
    detect_budget_overrun,
    normalize_transactions,
    summarize_by_month,
    top_n_discretionary,
)


def sample_df():
    return pd.DataFrame(
        [
            {"date": "2026-02-01", "description": "Coffee shop", "amount": 4.5},
            {"date": "2026-02-02", "description": "Movie ticket", "amount": 12.0},
            {"date": "2026-02-03", "description": "Bus ride", "amount": 2.5},
        ]
    )


def test_categorize_transactions():
    df = sample_df()
    normalized = normalize_transactions(df)
    categorized = categorize_transactions(normalized)
    assert "category" in categorized.columns
    assert categorized.loc[0, "category"] == "Food"
    assert categorized.loc[1, "category"] == "Entertainment"
    assert categorized.loc[2, "category"] == "Transport"


def test_summarize_by_month():
    df = sample_df()
    normalized = normalize_transactions(df)
    by_month = summarize_by_month(normalized)
    assert by_month.loc["2026-02"] == 19.0


def test_budget_overrun():
    df = sample_df()
    normalized = normalize_transactions(df)
    categorized = categorize_transactions(normalized)
    by_category = categorized.groupby("category")["amount"].sum()
    overruns = detect_budget_overrun(by_category, {"Food": 3.0, "Transport": 10.0})
    assert len(overruns) == 1
    assert overruns[0]["category"] == "Food"


def test_top_n_discretionary():
    df = sample_df()
    normalized = normalize_transactions(df)
    categorized = categorize_transactions(normalized)
    top_n = top_n_discretionary(categorized, n=1)
    assert len(top_n) == 1
    assert top_n.iloc[0]["description"] == "Movie ticket"

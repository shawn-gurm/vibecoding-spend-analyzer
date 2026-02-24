from typing import Dict, List

import pandas as pd

CATEGORY_RULES = {
    "Food": ["coffee", "cafe", "restaurant", "snack", "meal"],
    "Transport": ["bus", "train", "taxi", "uber", "subway"],
    "Entertainment": ["movie", "game", "concert", "ticket"],
}

DISCRETIONARY_CATEGORIES = {"Food", "Entertainment"}


def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date.astype(str)
    df["description"] = df["description"].astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    return df


def categorize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    categories: List[str] = []

    for desc in df["description"]:
        desc_lower = desc.lower()
        category = "Other"
        for key, keywords in CATEGORY_RULES.items():
            if any(k in desc_lower for k in keywords):
                category = key
                break
        categories.append(category)

    df["category"] = categories
    return df


def summarize_by_month(df: pd.DataFrame) -> pd.Series:
    temp = df.copy()
    temp["month"] = pd.to_datetime(temp["date"]).dt.to_period("M").astype(str)
    return temp.groupby("month")["amount"].sum()


def summarize_by_category(df: pd.DataFrame) -> pd.Series:
    return df.groupby("category")["amount"].sum()


def detect_budget_overrun(
    by_category: pd.Series, budgets: Dict[str, float]
) -> List[Dict[str, float]]:
    overruns: List[Dict[str, float]] = []
    for category, spend in by_category.items():
        budget = budgets.get(category)
        if budget is not None and spend > budget:
            overruns.append({"category": category, "spend": float(spend), "budget": budget})
    return overruns


def top_n_discretionary(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    temp = df[df["category"].isin(DISCRETIONARY_CATEGORIES)]
    return temp.sort_values(by="amount", ascending=False).head(n)

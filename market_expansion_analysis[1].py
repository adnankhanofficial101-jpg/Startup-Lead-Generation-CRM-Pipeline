"""
Market Expansion Strategy Analysis
Indian Startup Funding Dataset (Kaggle) - 2015-2020

This script analyzes the FinTech / Online Lending sub-sector to identify
competitive concentration and geographic expansion opportunities for a
focal company (Lendingkart).

Output: cleaned dataset, competitor summary table, and city-gap analysis
printed to console and exported as CSVs for the report.
"""

import pandas as pd
import numpy as np

# ---------------------------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------------------------
INPUT_FILE = "startup_funding.csv"
df = pd.read_csv(INPUT_FILE, encoding="utf-8")
df.columns = [c.strip() for c in df.columns]


# ---------------------------------------------------------------------------
# 2. CLEAN DATA
# ---------------------------------------------------------------------------
def clean_amount(value):
    """Convert messy 'Amount in USD' strings into numeric values.
    Handles commas, 'Undisclosed', 'N/A', and similar non-numeric entries.
    """
    if pd.isna(value):
        return np.nan
    value = str(value).strip()
    if value.lower() in ["undisclosed", "unknown", "n/a", "na", "nan", ""]:
        return np.nan
    value = value.replace(",", "")
    try:
        return float(value)
    except ValueError:
        return np.nan


df["Amount_clean"] = df["Amount in USD"].apply(clean_amount)
df["Date_clean"] = pd.to_datetime(
    df["Date dd/mm/yyyy"], format="%d/%m/%Y", errors="coerce"
)
df["Year"] = df["Date_clean"].dt.year
df["Industry Vertical"] = df["Industry Vertical"].astype(str).str.strip()
df["SubVertical_low"] = df["SubVertical"].astype(str).str.lower()

print(f"Total records: {len(df)}")
print(f"Records with valid funding amount: {df['Amount_clean'].notna().sum()}")
print(f"Year range: {int(df['Year'].min())}-{int(df['Year'].max())}\n")


# ---------------------------------------------------------------------------
# 3. INDUSTRY-LEVEL OVERVIEW
# ---------------------------------------------------------------------------
yearly_funding = df.groupby("Year")["Amount_clean"].sum()
yearly_deals = df.groupby("Year").size()

print("=== Funding by Year (USD) ===")
print(yearly_funding, "\n")

print("=== Deal Count by Year ===")
print(yearly_deals, "\n")


# ---------------------------------------------------------------------------
# 4. FILTER TO FINTECH / LENDING SUB-SECTOR
# ---------------------------------------------------------------------------
fintech_mask = df["Industry Vertical"].str.contains(
    "fintech|financial services|finance", case=False, na=False
) | df["SubVertical_low"].str.contains(
    "fintech|lending|payment|insurance|wealth|invest", case=False, na=False
)
fintech = df[fintech_mask].copy()

lending_mask = fintech["SubVertical_low"].str.contains("lending", na=False)
lending = fintech[lending_mask].copy()

print(f"FinTech-related deals: {len(fintech)}")
print(f"Online Lending sub-sector deals: {len(lending)}\n")


# ---------------------------------------------------------------------------
# 5. NORMALIZE COMPANY NAME VARIANTS
# ---------------------------------------------------------------------------
NAME_MAP = {
    "lendingkart": "Lendingkart",
    "capitalfloat": "Capital Float",
    "ayefinance": "Aye Finance",
    "neogrowth": "NeoGrowth",
    "neogrowthcredit": "NeoGrowth",
    "zestmoney": "ZestMoney",
    "paysense": "PaySense",
    "ziploan": "ZipLoan",
    "kissht": "Kissht",
    "krazybee": "KrazyBee",
    "fivestargroup": "Five Star Group",
    "indifi": "Indifi",
    "kinaracapital": "Kinara Capital",
    "ofbusiness": "OfBusiness",
    "loantap": "LoanTap",
    "cashe": "CashE",
}


def normalize_company(name):
    key = str(name).strip().lower().replace(" ", "").replace("-", "").replace(".", "")
    return NAME_MAP.get(key, name)


lending["Company"] = lending["Startup Name"].apply(normalize_company)


# ---------------------------------------------------------------------------
# 6. COMPETITOR SUMMARY TABLE
# ---------------------------------------------------------------------------
competitor_summary = (
    lending.groupby("Company")
    .agg(
        Total_Funding_USD=("Amount_clean", "sum"),
        Funding_Rounds=("Amount_clean", "count"),
        Cities=(
            "City  Location",
            lambda x: ", ".join(sorted(set(str(c) for c in x if str(c) != "nan"))),
        ),
    )
    .sort_values("Total_Funding_USD", ascending=False)
)

print("=== Top 15 Competitors by Total Funding ===")
print(competitor_summary.head(15), "\n")


# ---------------------------------------------------------------------------
# 7. CITY CONCENTRATION / MARKET GAP ANALYSIS
# ---------------------------------------------------------------------------
city_distribution = lending["City  Location"].value_counts()

print("=== Lending Sector Deals by City ===")
print(city_distribution, "\n")

# Cities with zero presence in the lending sector (potential expansion targets)
ALL_MAJOR_CITIES = [
    "Jaipur", "Indore", "Lucknow", "Coimbatore", "Kochi",
    "Bhopal", "Nagpur", "Chandigarh", "Patna",
]
underserved = [c for c in ALL_MAJOR_CITIES if c not in city_distribution.index]
print(f"Tier-2 cities with NO lending-sector competitor presence: {underserved}\n")


# ---------------------------------------------------------------------------
# 8. EXPORT RESULTS FOR THE REPORT
# ---------------------------------------------------------------------------
competitor_summary.to_csv("competitor_summary.csv")
city_distribution.to_csv("city_distribution.csv", header=["Deal_Count"])
yearly_funding.to_csv("yearly_funding.csv", header=["Total_Funding_USD"])

print("Exported: competitor_summary.csv, city_distribution.csv, yearly_funding.csv")

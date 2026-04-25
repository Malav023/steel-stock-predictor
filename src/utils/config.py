from dotenv import load_dotenv
import os
import pathlib

load_dotenv()

ALPHA_VANTAGE_KEY=os.getenv("ALPHA_VANTAGE_KEY")
NEWS_API_KEY=os.getenv("NEWS_API_KEY")
FRED_API_KEY=os.getenv("FRED_API_KEY")

START_DATE="2018-01-01"
RESAMPLE_FREQ="W-FRI"

# STOCK TICKERS  (NSE via yfinance — suffix .NS)
STOCK_TICKERS = [
    "TATASTEEL.NS",   # Tata Steel
    "JSWSTEEL.NS",    # JSW Steel
    "SAIL.NS",        # Steel Authority of India
    "JINDALSTEL.NS",  # Jindal Steel & Power
    "NMDC.NS",        # NMDC (iron ore mining)
    "HINDALCO.NS",    # Hindalco (aluminium — correlated raw material)
    "NATIONALUM.NS",  # NALCO (aluminium)
    "HINDCOPPER.NS",  # Hindustan Copper
]

# Benchmark indices — for relative strength features
INDEX_TICKERS = [
    "^NSEI",          # Nifty 50
    "^CNXMETAL",      # Nifty Metal Index — direct peer group
    "NIFTYAUTO.NS",   # Nifty Auto — downstream steel consumer
]

# Alpha Vantage commodity functions — add/remove freely
COMMODITY_FUNCTIONS = {
    "steel_hot_rolled":  {"function": "STEEL_HR",      "interval": "monthly"},
    "iron_ore":          {"function": "IRON_ORE",       "interval": "monthly"},
    "copper":            {"function": "COPPER",         "interval": "monthly"},
    "aluminum":          {"function": "ALUMINUM",       "interval": "monthly"},
    "coal":              {"function": "COAL",           "interval": "monthly"},
    "natural_gas":       {"function": "NATURAL_GAS",    "interval": "monthly"},
    "crude_oil_wti":     {"function": "WTI",            "interval": "weekly"},
    "crude_oil_brent":   {"function": "BRENT",          "interval": "weekly"},
}
 
ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"

# FRED series — each is a real FRED series ID
FRED_SERIES = {
    # Shipping costs — proxy for raw material logistics
    "baltic_dry_index":       "DPCREDIT",     # Baltic Dry Index proxy (use BDIY if available)
 
    # Energy — steel is extremely energy-intensive
    "crude_oil_wti":          "DCOILWTICO",   # WTI crude daily
    "us_natural_gas":         "DHHNGSP",      # Henry Hub natural gas
 
    # US macro — global demand signal
    "us_cpi":                 "CPIAUCSL",     # US inflation
    "us_ppi_steel":           "PCU331110331110",  # US PPI for steel mill products
    "us_industrial_prod":     "INDPRO",       # Industrial production index
 
    # Global trade context
    "us_china_imports":       "IMPCH",        # US imports from China (trade war proxy)
    "dollar_index":           "DTWEXBGS",     # USD broad trade-weighted index
 
    # Interest rates — affect capex and construction demand for steel
    "us_10yr_yield":          "DGS10",
    "india_policy_rate":      "INDIRLTLT01STM", # India long-term interest rate
}
 
FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

# World Bank indicator codes
WORLD_BANK_INDICATORS = {
    # India macro
    "india_gdp_growth":          "NY.GDP.MKTP.KD.ZG",   # annual % GDP growth
    "india_inflation":           "FP.CPI.TOTL.ZG",       # CPI inflation
    "india_industry_value_added":"NV.IND.TOTL.ZS",       # industry as % of GDP
    "india_exports_growth":      "NE.EXP.GNFS.KD.ZG",    # exports growth
    "india_steel_production":    "IP.IND.MANF.ZS",       # manufacturing index proxy
 
    # Global context
    "china_gdp_growth":          "NY.GDP.MKTP.KD.ZG",   # China — fetch with country="CN"
    "world_gdp_growth":          "NY.GDP.MKTP.KD.ZG",   # World — fetch with country="1W"
    "global_inflation":          "FP.CPI.TOTL.ZG",       # World CPI
}

# Forex pairs
FOREX_PAIRS = [
    {"from_symbol": "USD", "to_symbol": "INR"},
    {"from_symbol": "CNY", "to_symbol": "INR"},
    {"from_symbol": "EUR", "to_symbol": "INR"},
]

# Country codes to fetch for World Bank calls
WORLD_BANK_COUNTRIES = {
    "india":  "IN",
    "china":  "CN",
    "world":  "1W",
    "us":     "US",
}
 
WORLD_BANK_BASE_URL = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"
 

# ──────────────────────────────────────────────
# GDELT SENTIMENT
# No key. Free. Historical archives back to 1979.
# Doc API: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
# gdeltdoc package: pip install gdeltdoc
#
# NOTE: Doc API officially supports last 3 months.
#       For historical, we use the tone timeline which
#       goes much further back via different endpoints.
# ──────────────────────────────────────────────
GDELT_KEYWORDS = [
    "India steel",
    "JSW Steel",
    "Tata Steel India",
    "SAIL steel India",
    "NMDC iron ore",
    "India steel tariff",
    "India steel demand",
    "India infrastructure steel",
    "China steel dumping India",
    "PLI steel India",
    "India iron ore price",
    "India metal industry",
]
 
# GDELT tone timeline returns average sentiment score per time period
# Score range: -100 (very negative) to +100 (very positive)
# In practice, most financial news sits between -10 and +10
GDELT_TIMESPAN     = "3m"    # for incremental updates (last 3 months)
GDELT_MAX_RECORDS  = 250     # max per article_search call

NEWS_API_KEYWORDS = [
    "India steel",
    "JSW Steel",
    "Tata Steel",
    "SAIL steel",
    "iron ore India",
    "steel tariff India",
    "India metal",
]
 
NEWS_API_BASE_URL  = "https://newsapi.org/v2/everything"
NEWS_API_LANGUAGE  = "en"
NEWS_API_SORT_BY   = "publishedAt"
NEWS_API_PAGE_SIZE = 100

PROJECT_ROOT=pathlib.Path(__file__).resolve().parents[2]
RAW_DATA_DIR       = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR         = PROJECT_ROOT / "data" / "models"
 
# Cache filenames — one file per data source
CACHE_FILES = {
    "stocks":      RAW_DATA_DIR / "stocks.parquet",
    "indices":     RAW_DATA_DIR / "indices.parquet",
    "commodities": RAW_DATA_DIR / "commodities.parquet",
    "forex":       RAW_DATA_DIR / "forex.parquet",
    "fred":        RAW_DATA_DIR / "fred.parquet",
    "world_bank":  RAW_DATA_DIR / "world_bank.parquet",
    "gdelt":       RAW_DATA_DIR / "gdelt.parquet",
    "news":        RAW_DATA_DIR / "news_sentiment.parquet",
}
 
# Create directories if they don't exist
for _dir in [RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR]:
    _dir.mkdir(parents=True, exist_ok=True)
 
 
# rate limiting 
ALPHA_VANTAGE_DELAY_SECONDS = 13  
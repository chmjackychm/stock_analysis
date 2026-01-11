
import akshare as ak
import pandas as pd

code = "688347"

print("--- 1. Bid/Ask & Realtime ---")
try:
    df_bid = ak.stock_bid_ask_em(symbol=code)
    print(df_bid)
except Exception as e:
    print(e)

print("\n--- 2. Market Cap & Basic Info ---")
try:
    df_info = ak.stock_individual_info_em(symbol=code)
    print(df_info)
except Exception as e:
    print(e)

print("\n--- 3. Financial Indicators (EPS, ROE) ---")
try:
    # stock_financial_abstract returns key indicators by reporting period
    df_fin = ak.stock_financial_abstract(symbol=code)
    print(df_fin.head())
except Exception as e:
    print(e)

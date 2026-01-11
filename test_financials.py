
import akshare as ak
import pandas as pd
import time

code = "688347"

print("1. Testing 1 year history...")
try:
    # default period is daily
    start_date = (pd.Timestamp.now() - pd.Timedelta(days=365)).strftime("%Y%m%d")
    current_date = pd.Timestamp.now().strftime("%Y%m%d")
    df_hist = ak.stock_zh_a_hist(symbol=code, start_date=start_date, end_date=current_date, adjust="qfq")
    print(f"History rows: {len(df_hist)}")
    print(df_hist.head(2))
except Exception as e:
    print(f"History failed: {e}")

print("\n2. Testing Financial Abstract...")
try:
    # stock_financial_abstract might be what we need for "financial data"
    # Or stock_financial_analysis_indicator
    df_fin = ak.stock_financial_abstract_ths(symbol=code, indicator="按年度")
    # Note: akshare interfaces change often, need to check what works. 
    # stock_financial_abstract_ths might not exist or be named differently.
    # Let's try a few.
    print("Trying stock_financial_abstract (if exists)...")
except Exception as e:
    print(f"Financial Abstract failed: {e}")

print("\n3. Testing Key Indicators (PE/PB/ROE)...")
try:
    # stock_a_lg_indicator for historical PE/PB
    df_ind = ak.stock_a_indicator_lg(symbol=code)
    print(f"Indicator rows: {len(df_ind)}")
    print(df_ind.tail(2))
except Exception as e:
    print(f"Key Indicators failed: {e}")

print("\n4. Testing Financial Reports (Balance Sheet/Income/CashFlow)...")
try:
    # stock_financial_report_sina
    # stock_zcfz_em (Balance Sheet)
    # stock_lrb_em (Income Statement)
    # stock_xjll_em (Cash Flow)
    df_lrb = ak.stock_lrb_em(symbol=code)
    print(f"Income Statement rows: {len(df_lrb)}")
    print(df_lrb.head(2))
except Exception as e:
    print(f"Financial Reports failed: {e}")


import akshare as ak
import pandas as pd

code = "688347"

print("1. Testing stock_financial_abstract...")
try:
    df = ak.stock_financial_abstract(symbol=code)
    print(df.head())
except Exception as e:
    print(f"stock_financial_abstract failed: {e}")

print("\n2. Testing stock_zh_valuation_baidu...")
try:
    df = ak.stock_zh_valuation_baidu(symbol=code)
    print(df.head())
except Exception as e:
    print(f"stock_zh_valuation_baidu failed: {e}")

print("\n3. Testing stock_lrb_em (Income Statement)...")
try:
    # Try positional arg or different keyword
    df = ak.stock_lrb_em(symbol=code) 
    print(df.head())
except Exception as e:
    print(f"stock_lrb_em with symbol failed: {e}")
    try:
        df = ak.stock_lrb_em(date="20240331") # Maybe it's by date? No, that's macro.
        print("stock_lrb_em by date worked (unexpected)")
    except:
        pass

print("\n4. Testing stock_financial_analysis_indicator...")
try:
    df = ak.stock_financial_analysis_indicator(symbol=code)
    print(df.head())
except Exception as e:
    print(f"stock_financial_analysis_indicator failed: {e}")

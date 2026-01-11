
import akshare as ak
import time

print("Testing ak.stock_zh_a_spot_em() speed...")
start = time.time()
try:
    df = ak.stock_zh_a_spot_em()
    print(f"stock_zh_a_spot_em took {time.time() - start:.2f} seconds. Rows: {len(df)}")
except Exception as e:
    print(f"stock_zh_a_spot_em failed: {e}")

print("\nTesting ak.stock_bid_ask_em(symbol='688347') speed...")
start = time.time()
try:
    df_bid = ak.stock_bid_ask_em(symbol="688347")
    print(f"stock_bid_ask_em took {time.time() - start:.2f} seconds.")
    print(df_bid)
except Exception as e:
    print(f"stock_bid_ask_em failed: {e}")

print("\nTesting ak.stock_individual_info_em(symbol='688347')...")
start = time.time()
try:
    info = ak.stock_individual_info_em(symbol="688347")
    print(f"stock_individual_info_em took {time.time() - start:.2f} seconds.")
    print(info)
except Exception as e:
    print(f"stock_individual_info_em failed: {e}")

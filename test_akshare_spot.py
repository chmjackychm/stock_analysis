
import akshare as ak
import pandas as pd

print("Testing ak.stock_zh_a_spot_em() ...")
try:
    df = ak.stock_zh_a_spot_em()
    print(f"Returned {len(df)} rows")
    print("Columns:", df.columns.tolist())
    
    code = "688347"
    # Try exact match first
    # Ensure types match for comparison
    df['代码'] = df['代码'].astype(str)
    
    match = df[df['代码'] == code]
    if len(match) > 0:
        print(f"Found exact match for {code}")
        print(match.iloc[0])
    else:
        print(f"No exact match for {code}")
        # Try searching by name
        match_name = df[df['名称'].str.contains("华虹")]
        if len(match_name) > 0:
             print("Found by name:")
             print(match_name)

except Exception as e:
    print(f"Error: {e}")


import akshare as ak

print("Searching for financial functions...")
funcs = [f for f in dir(ak) if 'financial' in f or 'indicator' in f or 'lrb' in f or 'zcfz' in f or 'xjll' in f]
for f in funcs:
    print(f)

print("\nSearching for valuation functions...")
funcs = [f for f in dir(ak) if 'pe' in f or 'pb' in f or 'valuation' in f or 'lg' in f]
for f in funcs:
    print(f)

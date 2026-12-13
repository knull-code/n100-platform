import os
import pandas as pd

keys = ["analysis", "balancesheet", "cashflow", "companies",
        "documents", "profitandloss", "prosandcons"]

for name in sorted(os.listdir("data")):
    if any(k in name.lower() for k in keys):
        df = pd.read_excel(os.path.join("data", name), header=None, nrows=4)
        print("\n" + name)
        for i in range(len(df)):
            print(i, [str(x) for x in df.iloc[i].tolist()])
            
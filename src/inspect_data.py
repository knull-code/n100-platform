import os
import pandas as pd

folder = "data"
for name in sorted(os.listdir(folder)):
    path = os.path.join(folder, name)
    try:
        if name.lower().endswith(".csv"):
            df = pd.read_csv(path)
        else:
            df = pd.read_excel(path)
        print(f"\n{name}  rows={len(df)}")
        print(list(df.columns))
    except Exception as e:
        print(f"\n{name}  could not read: {e}")
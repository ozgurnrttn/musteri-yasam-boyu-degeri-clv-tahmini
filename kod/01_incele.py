import pandas as pd, numpy as np
import sys
src = sys.argv[1] if len(sys.argv)>1 else r"veri/online_retail_II.xlsx"
xl = pd.ExcelFile(src)
print("SHEETS:", xl.sheet_names)
frames=[]
for s in xl.sheet_names:
    d = xl.parse(s)
    d["__sheet"]=s
    print("\n===",s,"shape",d.shape)
    print(d.dtypes)
    print(d.head(3).to_string())
    frames.append(d)
df = pd.concat(frames, ignore_index=True)
print("\nTOTAL", df.shape)
print("cols", list(df.columns))
print("\nnulls:\n", df.isna().sum())
print("\ndate range:", df["InvoiceDate"].min(), "->", df["InvoiceDate"].max())
print("n invoices", df["Invoice"].astype(str).nunique(), "n cust", df["Customer ID"].nunique())
print("n countries", df["Country"].nunique())
print(df["Country"].value_counts().head(12))
inv = df["Invoice"].astype(str)
print("\ncancel invoices (C):", inv.str.startswith("C").sum())
print("other non-numeric invoices:", inv[~inv.str.replace("C","",regex=False).str.isdigit()].unique()[:20])
print("\nQuantity desc:\n", df["Quantity"].describe())
print("\nPrice desc:\n", df["Price"].describe())
print("neg qty rows", (df.Quantity<0).sum(), "| zero/neg price rows", (df.Price<=0).sum())
sc = df["StockCode"].astype(str)
nonstd = sc[~sc.str.match(r"^\d{5}[A-Za-z]*$")]
print("\nnon-standard stockcodes:", nonstd.nunique())
print(nonstd.value_counts().head(25))
df.to_pickle("cikti/raw.pkl")

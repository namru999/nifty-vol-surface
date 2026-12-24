import pandas as pd

def load_chain(path):
    df = pd.read_csv(path)
    df.columns = [" ".join(str(c).split()) for c in df.columns]   # clean spaces/newlines in headers
    df = df.rename(columns={
        "EXPIRY DATE": "expiry", "OPTION TYPE": "type", "STRIKE PRICE": "strike",
        "LTP": "price", "VOLUME (Contracts)": "volume", "OPEN INTEREST": "oi",
        "UNDERLYING VALUE": "spot",
    })
    for c in ["strike", "price", "volume", "oi", "spot"]:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce")  # "-" becomes NaN
    df["expiry"] = pd.to_datetime(df["expiry"], format="%d-%b-%Y")
    df["type"] = df["type"].str.strip().str[0]                    # "C" or "P"
    df = df[["expiry", "type", "strike", "price", "volume", "oi", "spot"]]
    return df[(df["volume"] > 0) & df["price"].notna()].reset_index(drop=True)   # traded today only
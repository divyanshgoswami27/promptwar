import re
import pandas as pd

DATE_WORDS=("date","time","timestamp","day")
AMOUNT_WORDS=("amount","expense","cost","price","spent","total")

def analyze(records):
    rows=[r for r in records if r.get("kind")=="row" and isinstance(r.get("data"),dict)]
    if not rows: return {"monthly":[],"expenses":None,"observations":[],"confidence":"low"}
    df=pd.DataFrame([r["data"] for r in rows]).replace("",pd.NA)
    datecols=[c for c in df if any(w in str(c).lower() for w in DATE_WORDS)]
    amountcols=[c for c in df if any(w in str(c).lower() for w in AMOUNT_WORDS)]
    monthly=[]; datecol=None
    for c in datecols:
        parsed=pd.to_datetime(df[c],errors="coerce",utc=True)
        if parsed.notna().any(): datecol=c; df["_month"]=parsed.dt.strftime("%Y-%m"); break
    if datecol:
        agg=df.dropna(subset=["_month"]).groupby("_month").size().reset_index(name="records").rename(columns={"_month":"month"})
        monthly=agg.to_dict("records")
    expenses=None
    if amountcols:
        c=amountcols[0]; vals=pd.to_numeric(df[c].astype(str).str.replace(r"[^0-9.\-]","",regex=True),errors="coerce")
        if vals.notna().any():
            cat=next((x for x in df if "category" in str(x).lower() or "type" in str(x).lower()),None)
            tmp=pd.DataFrame({"amount":vals,"category":df[cat].fillna("Uncategorized") if cat else "All expenses"}).dropna(subset=["amount"])
            expenses=tmp.groupby("category",dropna=False).amount.sum().reset_index().to_dict("records")
            if datecol:
                temp=pd.DataFrame({"month":df["_month"],"amount":vals}).dropna().groupby("month").amount.sum().reset_index()
                monthly=temp.rename(columns={"amount":"expense_total"}).to_dict("records")
    observations=[]
    if monthly: observations.append(f"Measured activity is available for {len(monthly)} month(s), based on the '{datecol}' field.")
    if expenses is not None: observations.append(f"Expense totals were computed from numeric values in '{amountcols[0]}'.")
    observations.append(f"Analytics cover {len(rows)} structured record(s); journal text is used as evidence, not counted as measured activity.")
    return {"monthly":monthly,"expenses":expenses,"observations":observations,"confidence":"medium" if datecol else "low"}

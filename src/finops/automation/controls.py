"""Read-only controls that create reviewable finance exceptions."""
import pandas as pd
def detect_exceptions(df: pd.DataFrame, threshold: float=0.15) -> pd.DataFrame:
    rows=[]
    for i,r in df.reset_index(drop=True).iterrows():
        ctx={"entity":r.entity,"period":r.reporting_period,"business_line":r.business_line,"source_row":i+1}
        for field in ["insurance_revenue","claims_incurred","premiums","acquisition_costs","operating_expenses"]:
            if float(r[field])<0: rows.append({**ctx,"control":"NEGATIVE_VALUE","severity":"high","field":field,"amount":float(r[field]),"action":"Review source mapping and sign convention"})
        for actual,budget,name in [("insurance_revenue","budget_revenue","REVENUE_VARIANCE"),("claims_incurred","budget_claims","CLAIMS_VARIANCE")]:
            a,b=float(r[actual]),float(r[budget])
            if b and abs(a-b)/abs(b)>threshold: rows.append({**ctx,"control":name,"severity":"medium","field":actual,"amount":a-b,"action":"Investigate drivers and budget assumptions"})
    return pd.DataFrame(rows,columns=["entity","period","business_line","source_row","control","severity","field","amount","action"])

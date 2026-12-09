import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[2]/'data'/'sales.csv'

REQUIRED_COULMUNS = ["date", "product", "category", "region", "units", "revenue"]

def validate_sales(df):
    """Raise a clear error if the file isn't usable"""
    missing = [c for c in REQUIRED_COULMUNS if c not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns {','.join(missing)}")
    return df[REQUIRED_COULMUNS]


def load_sales() -> pd.DataFrame:
    """read csv and add a month column"""
    df = pd.read_csv(DATA_PATH,parse_dates=['date'])
    df['month'] = df['date'].dt.strftime("%Y-%m")
    return df

def filter_sales(df,region=None,category=None,product=None,start=None,end=None):
    if region:
        df = df[df['region']==region]
    if product:
        df = df[df['product']==product]
    if category:
        df = df[df['category'] == category]
    if start:
        df = df[df['date'] >= pd.Timestamp(start)]
    if end:
        df =df[df['date']<= pd.Timestamp(end)]
    return df


def _revenue_by(df,column):
    result = df.groupby(column,as_index=False)['revenue'].sum()
    result['revenue'] = result['revenue'].round(2)
    return result

def revenue_by_month(df):
    return _revenue_by(df,'month').sort_values('month')

def revenue_by_region(df):
    return _revenue_by(df,'region').sort_values('revenue',ascending=False)

def revenue_by_product(df):
    return _revenue_by(df,'product').sort_values('revenue',ascending=False)

def revenue_by_category(df):
    return _revenue_by(df,'category').sort_values('revenue',ascending=False)


def monthly_change(df):
    monthly = revenue_by_month(df)
    monthly['pct_change'] = (monthly['revenue'].pct_change()*100).round(1)
    return monthly

def biggest_drops(df,month_a,month_b,top_n=10,value='revenue'):
    """Compare two months and list the region/category/product combos that fell the most."""
    keys = ['region','category','product']
    before = df[df['month'] == month_a].groupby(keys)[value].sum()
    after = df[df['month']== month_b].groupby(keys)[value].sum()

    out = pd.DataFrame({'before':before,'after':after}).fillna(0)
    out = out[out['before']>0]
    out['change'] = out['after'] - out['before']
    out['pct_change'] = (out['change']/out['before']*100).round(1)
    return out.sort_values('change').head(top_n).reset_index()

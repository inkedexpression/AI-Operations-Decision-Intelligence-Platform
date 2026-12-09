from app.analysis import (
    biggest_drops,
    filter_sales,
    load_sales,
    monthly_change,
    revenue_by_product,
    revenue_by_region,
    revenue_by_category
)

df = load_sales()
print("Rows:", len(df))

print("\n--- Revenue by region ---")
print(revenue_by_region(df))

print("\n--- Revenue by product ---")
print(revenue_by_product(df))

print("\n--- Revenue by category ---")
print(revenue_by_category(df))

print("\n--- Monthly revenue, all data ---")
print(monthly_change(df))


south_decor = filter_sales(df, region="South", category="Home Decor")
print("\n--- Monthly revenue, South Home Decor ---")
print(monthly_change(south_decor))

print("\n--- Biggest revenue drops, Sep to Oct ---")
print(biggest_drops(df, "2026-09", "2026-10"))

print("\n--- Biggest unit drops, Sep to Oct ---")
print(biggest_drops(df, "2026-09", "2026-10", value="units"))

planter = filter_sales(df, region="South", product="Ceramic Planter Set", start="2026-10-01", end="2026-10-31")
print(planter.groupby("date")["units"].sum())
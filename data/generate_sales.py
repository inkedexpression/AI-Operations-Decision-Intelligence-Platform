"""
generate_sales.py

Generates a synthetic daily sales dataset for BrightCart (2026-01-01 to 2026-11-30)
and saves it to sales.csv in the same folder.
"""

from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    # 1. Set a fixed random seed so every run produces the exact same numbers
    rng = np.random.default_rng(42)

    # 2. Define the product catalog: (product_name, category, unit_price)
    products = [
        ("Ceramic Planter Set", "Home Decor", 30.00),
        ("Linen Cushion Cover", "Home Decor", 15.00),
        ("Woven Wall Basket", "Home Decor", 22.00),
        ("Scented Candle Trio", "Home Decor", 18.00),
        ("Steel Water Bottle", "Kitchen", 12.00),
        ("Wooden Serving Tray", "Kitchen", 25.00),
        ("Ceramic Dinner Plate Set", "Kitchen", 40.00),
        ("Bamboo Cutting Board", "Kitchen", 20.00),
    ]

    # Define regions and their baseline demand multipliers
    region_multipliers = {
        "North": 1.0,
        "South": 1.1,
        "East": 0.9,
        "West": 1.0,
    }
    regions = list(region_multipliers.keys())

    # Choose a fixed base daily unit volume (between 4 and 8) once per product
    base_units_by_product = {
        name: int(rng.integers(4, 9)) for name, _, _ in products
    }

    # 3. Build the full grid of dates x products x regions (334 x 8 x 4 = 10,688 rows)
    dates = pd.date_range("2026-01-01", "2026-11-30", freq="D")

    rows = []
    for dt in dates:
        for product_name, category, unit_price in products:
            for region in regions:
                rows.append((dt, product_name, category, region, unit_price))

    df = pd.DataFrame(
        rows, columns=["dt", "product", "category", "region", "unit_price"]
    )

    # 4. Calculate baseline daily demand before planted anomalies
    # Map base product units and region multipliers onto each row
    base_units = df["product"].map(base_units_by_product).to_numpy(dtype=float)
    reg_mult = df["region"].map(region_multipliers).to_numpy(dtype=float)

    # 1% monthly growth across the year (Jan = 1.00, Feb = 1.01, ..., Nov = 1.10)
    months_elapsed = df["dt"].dt.month - 1
    growth_mult = 1.0 + 0.01 * months_elapsed.to_numpy(dtype=float)

    # 15% higher sales on weekends (Saturday = 5, Sunday = 6)
    is_weekend = df["dt"].dt.dayofweek >= 5
    weekend_mult = np.where(is_weekend, 1.15, 1.0)

    # Random daily noise of roughly +/-10% per row
    noise_mult = rng.uniform(0.90, 1.10, size=len(df))

    # Combine all baseline factors
    expected_units = base_units * reg_mult * growth_mult * weekend_mult * noise_mult

    # 5. Apply planted patterns on top of baseline demand
    # Pattern 1a: South region, Ceramic Planter Set stockout (Oct 12 - Oct 31, -80% drop)
    # (Tuned slightly beyond 75% so overall South Home Decor drops ~20% vs Sept and
    # Ceramic Planter Set accounts for >60% of the total revenue drop.)
    mask_planter_drop = (
        (df["region"] == "South")
        & (df["product"] == "Ceramic Planter Set")
        & (df["dt"] >= "2026-10-12")
        & (df["dt"] <= "2026-10-31")
    )
    expected_units = np.where(mask_planter_drop, expected_units * 0.20, expected_units)

    # Pattern 1b: South region, other 3 Home Decor products paused campaign (Oct 10 - Oct 31, ~17% drop)
    # (Tuned slightly beyond 15% so total South Home Decor drops 18.06% vs Sept
    # while Ceramic Planter Set accounts for 63.8% of the decline.)
    mask_other_decor_drop = (
        (df["region"] == "South")
        & (df["category"] == "Home Decor")
        & (df["product"] != "Ceramic Planter Set")
        & (df["dt"] >= "2026-10-10")
        & (df["dt"] <= "2026-10-31")
    )
    expected_units = np.where(mask_other_decor_drop, expected_units * 0.83, expected_units)

    # Pattern 2: Black Friday boost across all products and regions (Nov 20 - Nov 30, +30%)
    mask_black_friday = (df["dt"] >= "2026-11-20") & (df["dt"] <= "2026-11-30")
    expected_units = np.where(mask_black_friday, expected_units * 1.30, expected_units)

    # Pattern 3: Red herring in West Kitchen during all of June 2026 (-8%)
    mask_west_kitchen_june = (
        (df["region"] == "West")
        & (df["category"] == "Kitchen")
        & (df["dt"].dt.month == 6)
    )
    expected_units = np.where(mask_west_kitchen_june, expected_units * 0.92, expected_units)

    # Pattern 4: Single-day outlier in North for Linen Cushion Cover on 2026-03-14 (5x)
    mask_outlier = (
        (df["region"] == "North")
        & (df["product"] == "Linen Cushion Cover")
        & (df["dt"] == "2026-03-14")
    )
    expected_units = np.where(mask_outlier, expected_units * 5.0, expected_units)

    # 6. Finalize integer units, calculate revenue, and format columns
    df["units"] = np.maximum(0, np.rint(expected_units)).astype(int)
    df["revenue"] = (df["units"] * df["unit_price"]).round(2)
    df["date"] = df["dt"].dt.strftime("%Y-%m-%d")

    output_df = df[["date", "product", "category", "region", "units", "revenue"]]

    # Write sales.csv into the exact same folder as this script
    output_path = Path(__file__).resolve().parent / "sales.csv"
    output_df.to_csv(output_path, index=False)

    # 7. Print summary verification checks
    df["month"] = df["dt"].dt.to_period("M")

    # Check 1: Row count
    print(f"1. Row count: {len(output_df):,}\n")

    # Check 2: Total revenue per month (all data)
    print("2. Total revenue per month (all data):")
    monthly_rev = df.groupby("month")["revenue"].sum()
    for month, rev in monthly_rev.items():
        print(f"   {month}: ₹{rev:,.2f}")
    print()

    # Check 3: South Home Decor revenue for September and October, and % change
    south_decor = df[(df["region"] == "South") & (df["category"] == "Home Decor")]
    sep_rev = south_decor[south_decor["dt"].dt.month == 9]["revenue"].sum()
    oct_rev = south_decor[south_decor["dt"].dt.month == 10]["revenue"].sum()
    pct_change_south = ((oct_rev - sep_rev) / sep_rev) * 100

    # Also verify Ceramic Planter Set's share of that decline
    planter_south = south_decor[south_decor["product"] == "Ceramic Planter Set"]
    planter_drop = (
        planter_south[planter_south["dt"].dt.month == 10]["revenue"].sum()
        - planter_south[planter_south["dt"].dt.month == 9]["revenue"].sum()
    )
    total_drop = oct_rev - sep_rev
    planter_share = (planter_drop / total_drop) * 100

    print("3. South Home Decor revenue (September vs October 2026):")
    print(f"   September 2026: ₹{sep_rev:,.2f}")
    print(f"   October 2026:   ₹{oct_rev:,.2f}")
    print(f"   % Change:       {pct_change_south:.2f}% (Planter share of drop: {planter_share:.1f}%)\n")

    # Check 4: Ceramic Planter Set units in South per month
    print("4. Ceramic Planter Set units in South per month:")
    planter_units_monthly = planter_south.groupby("month")["units"].sum()
    for month, units in planter_units_monthly.items():
        print(f"   {month}: {units:,} units")
    print()

    # Check 5: Home Decor % change from September to October for North, East, and West
    print("5. Home Decor % change (September to October 2026) for North, East, and West:")
    for reg in ["North", "East", "West"]:
        reg_decor = df[(df["region"] == reg) & (df["category"] == "Home Decor")]
        r_sep = reg_decor[reg_decor["dt"].dt.month == 9]["revenue"].sum()
        r_oct = reg_decor[reg_decor["dt"].dt.month == 10]["revenue"].sum()
        r_pct = ((r_oct - r_sep) / r_sep) * 100
        print(f"   {reg:<5}: {r_pct:+.2f}% (₹{r_sep:,.2f} -> ₹{r_oct:,.2f})")


if __name__ == "__main__":
    main()

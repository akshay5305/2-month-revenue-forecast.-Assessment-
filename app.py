import pandas as pd
from dateutil.relativedelta import relativedelta
import sys

print("Script started!")

input_file = 'company_metrics.csv'
output_file = 'forecast.csv'

try:
    print("Trying to load CSV...")
    df = pd.read_csv(input_file)
    print("CSV loaded successfully!")

    expected_columns = ['month', 'revenue', 'new_customers', 'marketing_spend']
    if list(df.columns) != expected_columns:
        raise ValueError(f"CSV must have columns: {expected_columns}")

    df['month_date'] = pd.to_datetime(df['month'], format='%Y-%m')
    df = df.sort_values('month_date').reset_index(drop=True)

    if len(df) != 6:
        raise ValueError("CSV must contain exactly 6 rows of data.")

    for i in range(1, len(df)):
        expected_date = df.loc[i-1, 'month_date'] + relativedelta(months=1)
        if df.loc[i, 'month_date'] != expected_date:
            raise ValueError(f"Months are not consecutive. Gap between {df.loc[i-1, 'month']} and {df.loc[i, 'month']}")

    start_month = df.loc[0, 'month']
    end_month = df.loc[5, 'month']
    print(f"Period: {start_month} to {end_month}")

    total_revenue = df['revenue'].sum()
    avg_revenue = round(total_revenue / 6)
    print(f"Total Revenue: ₹{total_revenue:,} | Avg Monthly: ₹{avg_revenue:,}")

    last = df.loc[5, 'revenue']
    prev = df.loc[4, 'revenue']
    growth = ((last - prev) / prev * 100) if prev != 0 else 0
    print(f"Latest MoM Growth ({df.loc[5, 'month']} vs {df.loc[4, 'month']}): {growth:+.1f}%")

    best_row = df.loc[df['revenue'].idxmax()]
    print(f"Best Month: {best_row['month']} (₹{int(best_row['revenue']):,})")

    df['safe_customers'] = df['new_customers'].replace(0, 1)
    df['CAC'] = df['marketing_spend'] / df['safe_customers']
    avg_cac = round(df['CAC'].mean())
    print(f"Avg CAC: ₹{avg_cac:,}")

    last_3_avg = round(df['revenue'].iloc[-3:].mean())
    last_2_avg = df['revenue'].iloc[-2:].mean()
    forecast_next = last_3_avg
    forecast_following = round((last_2_avg + forecast_next) / 3)

    last_month = df.loc[5, 'month_date']
    next_month = last_month + relativedelta(months=1)
    following_month = last_month + relativedelta(months=2)

    print(f"Forecast Next Month ({next_month.strftime('%Y-%m')}): ₹{forecast_next:,}")
    print(f"Forecast Following Month ({following_month.strftime('%Y-%m')}): ₹{forecast_following:,}")

    forecast_df = pd.DataFrame({
        'month': [next_month.strftime('%Y-%m'), following_month.strftime('%Y-%m')],
        'revenue_forecast': [forecast_next, forecast_following]
    })
    forecast_df.to_csv(output_file, index=False)
    print(f"Forecast saved to {output_file}")

except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

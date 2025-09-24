"""
Professional Streamlit Demo - Sales & Finance Analysis
Features:
- Loads synthetic sales & finance CSVs (included)
- KPIs, interactive filters, time-series charts, product/category breakdowns
- Simple forecasting (linear regression on month index) for revenue
- Export/Download filtered data
Requirements: pandas, numpy, scikit-learn, matplotlib, streamlit, openpyxl (for excel download)
Run: streamlit run pro_sales_finance_app.py
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from io import BytesIO

st.set_page_config(page_title="Pro Sales & Finance Dashboard", layout="wide")

@st.cache_data
def load_sales(path="sales_data.csv"):
    df = pd.read_csv(path, parse_dates=["date"])
    return df

@st.cache_data
def load_finance(path="finance_data.csv"):
    df = pd.read_csv(path, parse_dates=["date"])
    return df

sales = load_sales("sales_data.csv")
finance = load_finance("finance_data.csv")

# Sidebar filters
st.sidebar.header("Filters")
min_date = sales['date'].min().date()
max_date = sales['date'].max().date()
date_range = st.sidebar.date_input("Date range", [min_date, max_date])
stores = st.sidebar.multiselect("Stores", options=sorted(sales['store_id'].unique()), default=sorted(sales['store_id'].unique()))
categories = st.sidebar.multiselect("Categories", options=sorted(sales['product_category'].unique()), default=sorted(sales['product_category'].unique()))

# filter data
start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
mask = (sales['date'] >= start) & (sales['date'] <= end) & (sales['store_id'].isin(stores)) & (sales['product_category'].isin(categories))
sales_f = sales.loc[mask].copy()
finance_mask = (finance['date'] >= start) & (finance['date'] <= end)
finance_f = finance.loc[finance_mask].copy()

# KPIs
st.title("Pro Sales & Finance Dashboard")
k1, k2, k3, k4 = st.columns(4)
total_revenue = sales_f['revenue'].sum()
total_units = sales_f['units_sold'].sum()
avg_order_value = (total_revenue / total_units) if total_units>0 else 0
gross_margin = 1 - sales_f['cost'].sum() / total_revenue if total_revenue>0 else 0
net_income = finance_f['net_income'].sum()

k1.metric("Total Revenue", f"${total_revenue:,.0f}")
k2.metric("Units Sold", f"{total_units:,}")
k3.metric("Avg Price per Unit", f"${avg_order_value:,.2f}")
k4.metric("Gross Margin", f"{gross_margin:.1%}")

st.markdown("----")

# Time-series revenue chart
st.subheader("Revenue over time")
rev_ts = sales_f.groupby("date")['revenue'].sum().reset_index()
fig, ax = plt.subplots(figsize=(10,4))
ax.plot(rev_ts['date'], rev_ts['revenue'])
ax.set_xlabel("Date"); ax.set_ylabel("Revenue")
st.pyplot(fig)

# Top categories & stores
st.subheader("Top categories and stores")
col1, col2 = st.columns(2)
with col1:
    cat_df = sales_f.groupby("product_category")['revenue'].sum().sort_values(ascending=False).reset_index()
    st.table(cat_df.head(10))
with col2:
    store_df = sales_f.groupby("store_id")['revenue'].sum().sort_values(ascending=False).reset_index()
    st.table(store_df.head(10))

# Simple forecasting: Linear Regression on month index
st.subheader("Revenue forecast (next 6 months) - simple linear model")
if len(rev_ts) >= 6:
    rev_ts = rev_ts.sort_values("date")
    rev_ts['month_idx'] = np.arange(len(rev_ts))
    X = rev_ts[['month_idx']].values
    y = rev_ts['revenue'].values
    model = LinearRegression().fit(X, y)
    future_idx = np.arange(len(rev_ts), len(rev_ts)+6).reshape(-1,1)
    preds = model.predict(future_idx)
    # show table
    future_dates = pd.date_range(start=rev_ts['date'].max() + pd.offsets.MonthBegin(1), periods=6, freq='M')
    forecast_df = pd.DataFrame({'date': future_dates, 'predicted_revenue': preds})
    fig2, ax2 = plt.subplots(figsize=(10,4))
    ax2.plot(rev_ts['date'], rev_ts['revenue'], label='Historical')
    ax2.plot(forecast_df['date'], forecast_df['predicted_revenue'], linestyle='--', label='Forecast')
    ax2.set_xlabel("Date"); ax2.set_ylabel("Revenue"); ax2.legend()
    st.pyplot(fig2)
    st.table(forecast_df.round(2))
else:
    st.write("Not enough data for forecasting.")

st.markdown("----")

# Finance insights
st.subheader("Finance summary")
st.write(finance_f.sort_values("date").reset_index(drop=True).tail(12))
st.write("Net income trend:")
fi_ts = finance_f.sort_values("date")
fig3, ax3 = plt.subplots(figsize=(10,3))
ax3.plot(fi_ts['date'], fi_ts['net_income'])
ax3.set_xlabel("Date"); ax3.set_ylabel("Net Income")
st.pyplot(fig3)

# Correlation heatmap (matplotlib)
st.subheader("Correlation between numeric metrics (filtered)")
num = sales_f[['units_sold','price_per_unit','marketing_spend','revenue','cost']].corr()
fig4, ax4 = plt.subplots(figsize=(6,5))
cax = ax4.matshow(num)
ax4.set_xticks(range(len(num.columns))); ax4.set_yticks(range(len(num.columns)))
ax4.set_xticklabels(num.columns, rotation=45, ha='left')
ax4.set_yticklabels(num.columns)
st.pyplot(fig4)

# Export filtered dataset
st.subheader("Download filtered data")
def to_excel(df):
    output = BytesIO()
    df.to_excel(output, index=False)
    return output.getvalue()

st.download_button("Download sales (filtered) as Excel", data=to_excel(sales_f), file_name="sales_filtered.xlsx", mime="application/vnd.ms-excel")

st.markdown("---")
st.write("Notes: This demo uses synthetic data. For production, connect to real data warehouse, add authentication, and consider richer forecasting methods (ARIMA, Prophet).")

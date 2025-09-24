# Pro Sales & Finance Demo (Streamlit + Power BI)

This package contains:
- `pro_sales_finance_app.py` : a professional Streamlit dashboard (Sales & Finance) using synthetic data.
- `sales_data.csv` and `finance_data.csv` : Power BI-ready datasets.
- Instructions below for using the Streamlit app and building a Power BI report using the provided CSV files.

---

## Run the Streamlit app locally

1. Create a virtual env (recommended) and install requirements:
```
pip install -r requirements.txt
```

2. Run the app:
```
streamlit run pro_sales_finance_app.py
```

The app will open on http://localhost:8501

---

## Power BI: Quick start with the provided CSVs

Files to use: `sales_data.csv`, `finance_data.csv` (both in this folder).

### Recommended visuals in Power BI Dashboard
1. **KPI tiles**: Total Revenue, Units Sold, Gross Margin, Net Income.
2. **Time series line chart**: Revenue over time (date on X, revenue on Y).
3. **Stacked column**: Revenue by product category per month.
4. **Map or Filled map**: If you add location fields per store later.
5. **Table**: Top products and top stores.
6. **Waterfall chart**: Build up from Revenue -> Cost -> Operating Expense -> Tax -> Net Income.
7. **Forecast**: Use built-in Analytics pane -> Forecast (Power BI desktop) on the revenue time-series visual.
8. **Slicers**: Date range, Store, Category.

### Useful DAX measures to create in Power BI
```DAX
Total Revenue = SUM(sales_data[revenue])
Total Units = SUM(sales_data[units_sold])
Total Cost = SUM(sales_data[cost])
Gross Profit = [Total Revenue] - [Total Cost]
Gross Margin % = DIVIDE([Gross Profit], [Total Revenue], 0)
Net Income = SUM(finance_data[net_income])

Revenue YoY = 
VAR ThisYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('sales_data'[date]))
RETURN DIVIDE([Total Revenue] - ThisYear, ThisYear, 0)
```

### Forecast in Power BI
- Select the Revenue time-series visual -> Analytics pane -> Forecast -> set periods (e.g., 6 months) -> apply.
- For better results, convert the date column to continuous monthly and set the aggregation to Sum on revenue.

---

## Files
- `sales_data.csv` (synthetic sales records, 36 months, multiple stores)
- `finance_data.csv` (monthly finance summary)

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference

orders = pd.read_csv("data/generated/orders_large.csv", parse_dates=['order_date'])
monthly_sales = orders.groupby(orders['order_date'].dt.to_period("M"))["total_amount"].sum().reset_index()
monthly_sales['order_date'] = monthly_sales['order_date'].astype(str)

wb = Workbook()
ws = wb.active
ws.title = "Monthly Sales"

# Write headers and data
ws.append(list(monthly_sales.columns))
for row in monthly_sales.values:
    ws.append(row.tolist())

# Add chart
chart = BarChart()
chart.title = "Monthly Sales Trend"
chart.x_axis.title = "Month"
chart.y_axis.title = "Sales"

data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "E5")

wb.save("dashboard/dashboard.xlsx")
print(" Excel file with chart saved.")

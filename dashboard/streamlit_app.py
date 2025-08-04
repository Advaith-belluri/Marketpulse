import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

st.set_page_config(page_title="MarketPulse Dashboard", layout="wide")
st.title("MarketPulse Dashboard")

@st.cache_data
def load_data():
    conn = sqlite3.connect("data/marketplace.db")
    orders = pd.read_sql("SELECT * FROM orders", conn, parse_dates=["order_date"])
    products = pd.read_sql("SELECT * FROM products", conn)
    sellers = pd.read_sql("SELECT * FROM sellers", conn)
    conn.close()

    products = products.drop(columns=["seller_id"], errors="ignore")
    orders_products = orders.merge(products, on="product_id", how="left")
    df = orders_products.merge(sellers, on="seller_id", how="left")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["day"] = df["order_date"].dt.date
    df["day_of_month"] = df["order_date"].dt.day

    return df

df = load_data()

# Sidebar
st.sidebar.title("Filters")

months = sorted(df["month"].unique())
selected_month = st.sidebar.selectbox("Select Month", months)
filtered_df = df[df["month"] == selected_month]

categories = filtered_df["category"].dropna().unique().tolist()
selected_categories = st.sidebar.multiselect("Product Categories", categories, default=categories)
filtered_df = filtered_df[filtered_df["category"].isin(selected_categories)]

sellers_list = filtered_df["seller_name"].dropna().unique().tolist()
selected_sellers = st.sidebar.multiselect("Sellers", sellers_list, default=sellers_list)
filtered_df = filtered_df[filtered_df["seller_name"].isin(selected_sellers)]

# KPIs
st.subheader(f"Summary for {selected_month}")
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"₹ {filtered_df['total_amount'].sum():,.0f}")
col2.metric("Total Orders", f"{len(filtered_df):,}")
col3.metric("Avg. Order Value", f"₹ {filtered_df['total_amount'].mean():,.0f}")

# Top Sellers
st.markdown("### Top 10 Sellers by Revenue")
top_sellers = filtered_df.groupby("seller_name")["total_amount"].sum().nlargest(10)

fig1, ax1 = plt.subplots()
top_sellers.plot(kind="bar", ax=ax1, color="skyblue")
ax1.set_ylabel("Revenue (₹)")
ax1.set_xlabel("Seller")
ax1.set_title("Top 10 Sellers")
ax1.tick_params(axis='x', labelrotation=30)
plt.xticks(fontsize=9)
plt.tight_layout()
st.pyplot(fig1)

# Daily Trend
st.markdown("### Daily Revenue Trend")
daily = filtered_df.groupby("day_of_month")["total_amount"].sum()

fig2, ax2 = plt.subplots()
daily.plot(kind="line", ax=ax2, marker="o", color="orange")
ax2.set_xlabel("Day of Month")
ax2.set_ylabel("Revenue (₹)")
ax2.set_title(f"Daily Revenue Trend for {selected_month}")
ax2.set_xticks(range(1, daily.index.max() + 1))
ax2.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
st.pyplot(fig2)

# Revenue by Category
st.markdown("### Revenue by Category")
cat_sales = filtered_df.groupby("category")["total_amount"].sum()

fig3, ax3 = plt.subplots()
cat_sales.plot(kind="pie", ax=ax3, autopct="%1.1f%%", startangle=90)
ax3.set_ylabel("")
ax3.set_title("Category Revenue Share")
plt.tight_layout()
st.pyplot(fig3)

# Raw Data
with st.expander("Show Raw Data Table"):
    st.dataframe(filtered_df.sort_values(by="order_date", ascending=False))

# SQL Explorer
st.markdown("---")
st.markdown("### Custom SQL Query Explorer")
st.markdown("Write custom SQL to explore across months, categories, sellers, etc.")

query = st.text_area("SQL Query")

if query:
    try:
        from pandasql import sqldf
        result = sqldf(query, {"df": df})
        st.success("Query executed successfully.")
        st.dataframe(result)
    except Exception as e:
        st.error(f"Error: {e}")

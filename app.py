import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="E-Commerce Analytics & RFM Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------------------------------------------------
# 2. DATA GENERATION & LOADING (Cached for performance)
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """Generates a realistic 15,000-row multi-table e-commerce dataset."""
    np.random.seed(42)
    n_orders = 15000
    n_customers = 4500

    # Generate Customer IDs
    customer_ids = [f"CUST_{i:04d}" for i in range(1, n_customers + 1)]
    
    # Generate Orders
    start_date = datetime(2025, 1, 1)
    random_days = np.random.randint(0, 365, size=n_orders)
    order_dates = [start_date + timedelta(days=int(d)) for d in random_days]
    
    categories = ["Electronics", "Fashion", "Home & Kitchen", "Beauty", "Books", "Sports"]
    cat_probs = [0.25, 0.25, 0.20, 0.15, 0.08, 0.07]
    
    cities = ["Bengaluru", "Mumbai", "Delhi NCR", "Hyderabad", "Pune", "Chennai"]
    
    df = pd.DataFrame({
        "Order_ID": [f"ORD_{i:05d}" for i in range(1, n_orders + 1)],
        "Customer_ID": np.random.choice(customer_ids, size=n_orders),
        "Order_Date": order_dates,
        "Category": np.random.choice(categories, size=n_orders, p=cat_probs),
        "City": np.random.choice(cities, size=n_orders),
        "Order_Value": np.round(np.random.lognormal(mean=7.2, sigma=0.6, size=n_orders), 2), # INR values
        "Delivery_Days": np.random.randint(1, 10, size=n_orders),
        "Order_Status": np.random.choice(["Delivered", "Canceled", "Returned"], size=n_orders, p=[0.88, 0.07, 0.05])
    })

    # Simulate realistic correlation: Late deliveries (>6 days) get lower review scores
    df["Review_Score"] = np.where(
        df["Delivery_Days"] > 6,
        np.random.choice([1, 2, 3], size=n_orders, p=[0.5, 0.3, 0.2]),
        np.random.choice([3, 4, 5], size=n_orders, p=[0.1, 0.3, 0.6])
    )
    
    return df

raw_df = load_data()

# ---------------------------------------------------------
# 3. SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.header("Filter Data")
selected_cities = st.sidebar.multiselect(
    "Select Cities:",
    options=raw_df["City"].unique(),
    default=raw_df["City"].unique()
)

selected_categories = st.sidebar.multiselect(
    "Select Categories:",
    options=raw_df["Category"].unique(),
    default=raw_df["Category"].unique()
)

# Filter out Canceled/Returned orders for valid revenue & customer analytics
df = raw_df[
    (raw_df["City"].isin(selected_cities)) &
    (raw_df["Category"].isin(selected_categories)) &
    (raw_df["Order_Status"] == "Delivered")
].copy()

# ---------------------------------------------------------
# 4. DATA TRANSFORMATION: RFM & COHORTS
# ---------------------------------------------------------
# --- RFM Calculation ---
snapshot_date = df["Order_Date"].max() + timedelta(days=1)

rfm = df.groupby("Customer_ID").agg({
    "Order_Date": lambda x: (snapshot_date - x.max()).days, # Recency
    "Order_ID": "count",                                    # Frequency
    "Order_Value": "sum"                                    # Monetary
}).reset_index()

rfm.columns = ["Customer_ID", "Recency", "Frequency", "Monetary"]

# Score from 1 to 5 (Note: lower Recency is better, so labels are reversed)
rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

def segment_customer(row):
    if row["R_Score"] >= 4 and row["F_Score"] >= 4:
        return "Champions"
    elif row["R_Score"] >= 3 and row["F_Score"] >= 3:
        return "Loyal Customers"
    elif row["R_Score"] >= 4 and row["F_Score"] <= 2:
        return "New / Promising"
    elif row["R_Score"] <= 2 and row["F_Score"] >= 3:
        return "At Risk (High Value)"
    else:
        return "Hibernating / Lost"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)

# --- Cohort Retention Calculation ---
df["Order_Month"] = df["Order_Date"].dt.to_period("M")
df["Cohort_Month"] = df.groupby("Customer_ID")["Order_Date"].transform("min").dt.to_period("M")

def get_month_diff(df):
    year_diff = df["Order_Month"].dt.year - df["Cohort_Month"].dt.year
    month_diff = df["Order_Month"].dt.month - df["Cohort_Month"].dt.month
    return year_diff * 12 + month_diff

df["Cohort_Index"] = get_month_diff(df)

cohort_data = df.groupby(["Cohort_Month", "Cohort_Index"])["Customer_ID"].nunique().reset_index()
cohort_counts = cohort_data.pivot(index="Cohort_Month", columns="Cohort_Index", values="Customer_ID")
cohort_sizes = cohort_counts.iloc[:, 0]
retention_matrix = cohort_counts.divide(cohort_sizes, axis=0) * 100
retention_matrix.index = retention_matrix.index.astype(str)

# ---------------------------------------------------------
# 5. DASHBOARD UI & VISUALIZATIONS
# ---------------------------------------------------------
st.title("📊 E-Commerce Sales, Cohort & RFM Analytics")
st.markdown("Actionable insights into revenue drivers, customer retention, and delivery operations.")

# Top KPI Cards
total_rev = df["Order_Value"].sum()
total_orders = df["Order_ID"].nunique()
aov = total_rev / total_orders if total_orders > 0 else 0
avg_rating = df["Review_Score"].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue (Delivered)", f"₹{total_rev:,.0f}")
col2.metric("Total Completed Orders", f"{total_orders:,}")
col3.metric("Average Order Value (AOV)", f"₹{aov:,.2f}")
col4.metric("Avg Customer Rating", f"{avg_rating:.2f} / 5.0")

st.divider()

# Multi-Tab Layout
tab1, tab2, tab3 = st.tabs([
    "📈 Executive Sales Overview", 
    "🎯 Customer RFM & Cohort Retention", 
    "🚚 Delivery Operations & Reviews"
])

# --- TAB 1: SALES OVERVIEW ---
with tab1:
    c1, c2 = st.columns([2, 1])
    
    with c1:
        monthly_sales = df.groupby(df["Order_Date"].dt.to_period("M").astype(str))["Order_Value"].sum().reset_index()
        fig_trend = px.line(
            monthly_sales, x="Order_Date", y="Order_Value", markers=True,
            title="Monthly Revenue Trend (INR)",
            labels={"Order_Date": "Month", "Order_Value": "Revenue (₹)"}
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with c2:
        cat_sales = df.groupby("Category")["Order_Value"].sum().sort_values(ascending=True).reset_index()
        fig_cat = px.bar(
            cat_sales, x="Order_Value", y="Category", orientation="h",
            title="Revenue by Product Category",
            labels={"Order_Value": "Revenue (₹)", "Category": ""}
        )
        st.plotly_chart(fig_cat, use_container_width=True)

# --- TAB 2: RFM & COHORTS ---
with tab2:
    st.subheader("RFM Customer Segmentation")
    r1, r2 = st.columns([1, 1.5])
    
    with r1:
        seg_counts = rfm["Segment"].value_counts().reset_index()
        seg_counts.columns = ["Segment", "Customer_Count"]
        fig_rfm = px.pie(
            seg_counts, names="Segment", values="Customer_Count", hole=0.4,
            title="Customer Distribution by RFM Segment"
        )
        st.plotly_chart(fig_rfm, use_container_width=True)
        
    with r2:
        seg_summary = rfm.groupby("Segment").agg(
            Customers=("Customer_ID", "count"),
            Avg_Recency_Days=("Recency", "mean"),
            Avg_Orders=("Frequency", "mean"),
            Avg_Spend=("Monetary", "mean")
        ).round(1).reset_index()
        st.markdown("**Segment Actionability Table**")
        st.dataframe(seg_summary, use_container_width=True, hide_index=True)
        st.info("💡 **Analyst Insight:** Target **'At Risk (High Value)'** customers with personalized win-back discounts, as they historically spend heavily but haven't ordered recently.")

    st.divider()
    st.subheader("Monthly Cohort Retention Heatmap (%)")
    fig_cohort = px.imshow(
        retention_matrix.round(1),
        text_auto=True,
        color_continuous_scale="Blues",
        labels=dict(x="Months Since First Purchase", y="Acquisition Cohort", color="Retention %"),
        aspect="auto"
    )
    st.plotly_chart(fig_cohort, use_container_width=True)

# --- TAB 3: OPERATIONS & REVIEWS ---
with tab3:
    o1, o2 = st.columns(2)
    
    with o1:
        deliv_review = df.groupby("Delivery_Days")["Review_Score"].mean().reset_index()
        fig_deliv = px.bar(
            deliv_review, x="Delivery_Days", y="Review_Score",
            title="Impact of Delivery Time on Customer Review Score",
            labels={"Delivery_Days": "Days Taken to Deliver", "Review_Score": "Average Star Rating"},
            color="Review_Score", color_continuous_scale="RdYlGn"
        )
        st.plotly_chart(fig_deliv, use_container_width=True)
        
    with o2:
        status_counts = raw_df[raw_df["City"].isin(selected_cities)]["Order_Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig_status = px.bar(
            status_counts, x="Status", y="Count", color="Status",
            title="Order Fulfillment Breakdown (Including Canceled/Returned)"
        )
        st.plotly_chart(fig_status, use_container_width=True)
        
    st.warning("⚠️ **Operational Finding:** Orders taking longer than **6 days** see a sharp drop in customer satisfaction (below 2.0 stars). Optimizing logistics for deliveries crossing Day 5 will protect brand retention.")

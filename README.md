# 📊 E-Commerce Sales, Cohort Retention & RFM Analytics Dashboard

An interactive business intelligence and customer analytics web application built with **Python, Pandas, Plotly, and Streamlit**. This project transforms raw transactional order logs into executive KPIs, behavioral customer segments, and operational insights.

🔗 **Live Interactive Dashboard:** *[Launch Dashboard](https://ecommerce-rfm-dashboard-o4qxsykdsdgidwhtxrxxw8.streamlit.app/)*

---

## 🎯 Business Problem
E-commerce businesses often lose revenue not from a lack of traffic, but from poor customer retention and unaddressed fulfillment bottlenecks. This dashboard answers three core business questions:
1. **Revenue Drivers:** Which product categories and metro cities drive top-line revenue and Average Order Value (AOV)?
2. **Customer Retention:** Who are our highest-value repeat buyers, which customers are slipping away, and how well do monthly acquisition cohorts retain over time?
3. **Operational Bottlenecks:** How do delivery delays impact customer review scores and order cancellations?

---

## 🛠️ Tech Stack & Methodology
* **Data Manipulation & ETL (`Pandas`, `NumPy`):** Cleaned transactional records, filtered canceled/returned orders for accurate revenue accounting, and engineered time-based cohort features.
* **RFM Segmentation (`Pandas`):** Scored customers (1–5 scale) across **Recency** (days since last purchase), **Frequency** (total orders), and **Monetary** (total spend) to classify buyers into actionable tiers (*Champions, Loyal Customers, New/Promising, At Risk, Hibernating*).
* **Cohort Retention Matrix (`Pandas`, `Plotly`):** Grouped customers by their first purchase month and tracked percentage retention across subsequent months via an interactive heatmap.
* **Interactive Web App (`Streamlit`, `Plotly`):** Built a multi-tab executive dashboard with dynamic city and category filters.

---

## 💡 Key Analytical Insights
* **Targeted Win-Back Opportunity:** Customers in the **"At Risk (High Value)"** segment show high historical spend but declining recency—making them the top priority for targeted retention discounts.
* **Logistics Impact on Satisfaction:** Orders taking longer than **6 days** to deliver experience a sharp drop in customer ratings (falling below 2.0 stars), proving that faster last-mile fulfillment directly protects brand loyalty.

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd ecommerce-rfm-dashboard
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

---

## 📂 Project Structure
```text
ecommerce-rfm-dashboard/
├── app.py              # Main Streamlit application, data pipeline, RFM & Cohort logic
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

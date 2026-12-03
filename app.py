
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------
st.set_page_config(
    page_title="Superstore Analytics",
    page_icon="📊",
    layout="wide"
)

# -----------------------------------
# CUSTOM DARK THEME
# -----------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #10131c;
    color: #ffffff;
}

[data-testid="stSidebar"] {
    background-color: #191e2b;
}

h1, h2, h3, p, label {
    color: #ffffff !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #202b3d, #283c4d);
    padding: 20px;
    border-radius: 14px;
    border-left: 5px solid #b8f542;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
}

[data-testid="stMetricLabel"] {
    color: #c5cbd5 !important;
}

[data-testid="stMetricValue"] {
    color: #b8f542 !important;
}

div[data-testid="stPlotlyChart"] {
    background-color: #191e2b;
    padding: 10px;
    border-radius: 12px;
}

.stButton button, .stDownloadButton button {
    background-color: #b8f542;
    color: #10131c;
    border-radius: 8px;
    font-weight: bold;
}

hr {
    border-color: #343c4c;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# LOAD DATASET
# -----------------------------------
@st.cache_data
def load_data():
    data = pd.read_csv("Superstore.csv", encoding="latin1")

    data["Order Date"] = pd.to_datetime(data["Order Date"])

    if "Ship Date" in data.columns:
        data["Ship Date"] = pd.to_datetime(data["Ship Date"])

    data["Year"] = data["Order Date"].dt.year
    data["Month"] = data["Order Date"].dt.month
    data["Month Name"] = data["Order Date"].dt.strftime("%b")
    data["Shipping Days"] = (
        data["Ship Date"] - data["Order Date"]
    ).dt.days if "Ship Date" in data.columns else 0

    return data


df = load_data()

# -----------------------------------
# DASHBOARD TITLE
# -----------------------------------
st.title("📊 SUPERSTORE SALES ANALYTICS")
st.markdown(
    "### Business Intelligence | Sales | Profit | Customer Insights"
)

st.divider()

# -----------------------------------
# SIDEBAR FILTERS
# -----------------------------------
st.sidebar.title("🎯 Dashboard Filters")

st.sidebar.markdown("### 🌎 Region")

regions = st.sidebar.multiselect(
    "Choose Region",
    options=sorted(df["Region"].dropna().unique()),
    default=sorted(df["Region"].dropna().unique())
)

st.sidebar.markdown("### 📦 Category")

categories = st.sidebar.multiselect(
    "Choose Category",
    options=sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique())
)

st.sidebar.markdown("### 👥 Customer Segment")

segments = st.sidebar.multiselect(
    "Choose Segment",
    options=sorted(df["Segment"].dropna().unique()),
    default=sorted(df["Segment"].dropna().unique())
)

st.sidebar.markdown("### 📅 Year")

years = st.sidebar.multiselect(
    "Choose Year",
    options=sorted(df["Year"].unique()),
    default=sorted(df["Year"].unique())
)

# -----------------------------------
# FILTER DATA
# -----------------------------------
filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Segment"].isin(segments)) &
    (df["Year"].isin(years))
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# -----------------------------------
# COLOR PALETTE
# -----------------------------------
colors = [
    "#B8F542",
    "#00C9A7",
    "#39A0ED",
    "#A78BFA",
    "#FF9F43",
    "#FF6384",
    "#F9E547"
]

chart_template = "plotly_dark"

# -----------------------------------
# KPI CALCULATIONS
# -----------------------------------
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_customers = filtered_df["Customer ID"].nunique()

avg_sales = filtered_df["Sales"].mean()
avg_profit = filtered_df["Profit"].mean()

# -----------------------------------
# KPI CARDS
# -----------------------------------
st.subheader("📈 Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Total Sales",
    f"${total_sales:,.0f}"
)

c2.metric(
    "💹 Total Profit",
    f"${total_profit:,.0f}"
)

c3.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

c4.metric(
    "👥 Total Customers",
    f"{total_customers:,}"
)

c5, c6 = st.columns(2)

c5.metric("Average Sales per Row", f"${avg_sales:,.2f}")
c6.metric("Average Profit per Row", f"${avg_profit:,.2f}")

st.divider()

# -----------------------------------
# MONTHLY SALES TREND
# -----------------------------------
st.subheader("📅 Monthly Sales Trend")

monthly_sales = (
    filtered_df.groupby(
        pd.Grouper(key="Order Date", freq="MS")
    )["Sales"]
    .sum()
    .reset_index()
)

fig1 = px.area(
    monthly_sales,
    x="Order Date",
    y="Sales",
    markers=True,
    title="Monthly Revenue Growth",
    color_discrete_sequence=["#B8F542"],
    template=chart_template
)

fig1.update_traces(
    line=dict(width=3),
    fillcolor="rgba(184,245,66,0.15)"
)

fig1.update_layout(
    height=420,
    xaxis_title="Month",
    yaxis_title="Sales ($)"
)

st.plotly_chart(fig1, use_container_width=True)

st.divider()

# -----------------------------------
# CATEGORY AND REGION ANALYSIS
# -----------------------------------
st.subheader("📊 Category & Region Analysis")

col1, col2 = st.columns(2)

with col1:

    category_data = (
        filtered_df.groupby("Category")[["Sales", "Profit"]]
        .sum()
        .reset_index()
    )

    fig2 = px.bar(
        category_data,
        x="Category",
        y="Sales",
        color="Category",
        text_auto=".2s",
        color_discrete_sequence=colors,
        title="Sales by Product Category",
        template=chart_template
    )

    fig2.update_layout(height=400, showlegend=False)

    st.plotly_chart(fig2, use_container_width=True)

with col2:

    region_data = (
        filtered_df.groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    fig3 = px.pie(
        region_data,
        names="Region",
        values="Sales",
        hole=0.55,
        color_discrete_sequence=colors,
        title="Region-wise Sales",
        template=chart_template
    )

    fig3.update_traces(
        textinfo="percent+label",
        textfont_size=13
    )

    fig3.update_layout(height=400)

    st.plotly_chart(fig3, use_container_width=True)

st.divider()

# -----------------------------------
# TOP 10 SELLING PRODUCTS
# -----------------------------------
st.subheader("🏆 Top 10 Selling Products")

top_products = (
    filtered_df.groupby("Product Name")["Sales"]
    .sum()
    .nlargest(10)
    .reset_index()
    .sort_values("Sales")
)

fig4 = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    color="Sales",
    color_continuous_scale="Viridis",
    text_auto=".2s",
    title="Top 10 Products by Revenue",
    template=chart_template
)

fig4.update_layout(height=500)

st.plotly_chart(fig4, use_container_width=True)

# -----------------------------------
# TOP 10 PROFITABLE PRODUCTS
# -----------------------------------
st.subheader("💎 Top 10 Most Profitable Products")

top_profit = (
    filtered_df.groupby("Product Name")["Profit"]
    .sum()
    .nlargest(10)
    .reset_index()
    .sort_values("Profit")
)

fig5 = px.bar(
    top_profit,
    x="Profit",
    y="Product Name",
    orientation="h",
    color="Profit",
    color_continuous_scale="Plasma",
    text_auto=".2s",
    title="Top 10 Products by Profit",
    template=chart_template
)

fig5.update_layout(height=500)

st.plotly_chart(fig5, use_container_width=True)

st.divider()

# -----------------------------------
# CUSTOMER SEGMENT ANALYSIS
# -----------------------------------
st.subheader("👥 Customer Segment Analysis")

col1, col2 = st.columns(2)

with col1:

    segment_data = (
        filtered_df.groupby("Segment")["Sales"]
        .sum()
        .reset_index()
    )

    fig6 = px.pie(
        segment_data,
        names="Segment",
        values="Sales",
        hole=0.4,
        color_discrete_sequence=colors,
        title="Sales by Customer Segment",
        template=chart_template
    )

    fig6.update_traces(textinfo="percent+label")

    st.plotly_chart(fig6, use_container_width=True)

with col2:

    subcategory_data = (
        filtered_df.groupby("Sub-Category")["Sales"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Sales")
    )

    fig7 = px.bar(
        subcategory_data,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        color="Sales",
        color_continuous_scale="Teal",
        title="Top 10 Sub-Categories",
        template=chart_template
    )

    fig7.update_layout(height=450)

    st.plotly_chart(fig7, use_container_width=True)

st.divider()

# -----------------------------------
# SHIPPING ANALYSIS
# -----------------------------------
st.subheader("🚚 Shipping Performance")

if "Ship Mode" in filtered_df.columns:

    shipping_data = (
        filtered_df.groupby("Ship Mode")["Sales"]
        .sum()
        .reset_index()
    )

    col1, col2 = st.columns(2)

    with col1:

        fig8 = px.bar(
            shipping_data,
            x="Ship Mode",
            y="Sales",
            color="Ship Mode",
            color_discrete_sequence=colors,
            title="Sales by Shipping Mode",
            template=chart_template
        )

        st.plotly_chart(fig8, use_container_width=True)

    with col2:

        if "Shipping Days" in filtered_df.columns:
            avg_shipping = filtered_df["Shipping Days"].mean()

            fig9 = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=avg_shipping,
                    title={"text": "Average Shipping Days"},
                    gauge={
                        "axis": {"range": [0, 10]},
                        "bar": {"color": "#B8F542"},
                        "steps": [
                            {"range": [0, 3], "color": "#00C9A7"},
                            {"range": [3, 6], "color": "#FFB84D"},
                            {"range": [6, 10], "color": "#FF6384"}
                        ]
                    }
                )
            )

            fig9.update_layout(
                template=chart_template,
                height=350
            )

            st.plotly_chart(fig9, use_container_width=True)

st.divider()

# -----------------------------------
# SALES AND PROFIT RELATIONSHIP
# -----------------------------------
st.subheader("🔍 Sales vs Profit Analysis")

fig10 = px.scatter(
    filtered_df,
    x="Sales",
    y="Profit",
    color="Category",
    size="Quantity",
    hover_name="Product Name",
    color_discrete_sequence=colors,
    title="Relationship Between Sales and Profit",
    template=chart_template
)

fig10.update_layout(height=450)

st.plotly_chart(fig10, use_container_width=True)

st.divider()

# -----------------------------------
# DATA TABLE 1: CATEGORY SUMMARY
# -----------------------------------
st.subheader("📋 Category Performance Table")

category_table = (
    filtered_df.groupby("Category")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Orders=("Order ID", "nunique")
    )
    .reset_index()
)

category_table.columns = [
    "Category",
    "Total Sales ($)",
    "Total Profit ($)",
    "Quantity Sold",
    "Orders"
]

st.dataframe(
    category_table.style.format({
        "Total Sales ($)": "${:,.2f}",
        "Total Profit ($)": "${:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

# -----------------------------------
# DATA TABLE 2: TOP CUSTOMERS
# -----------------------------------
st.subheader("🌟 Top 10 Customers")

customer_table = (
    filtered_df.groupby("Customer Name")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Orders=("Order ID", "nunique")
    )
    .reset_index()
    .nlargest(10, "Total_Sales")
)

customer_table.columns = [
    "Customer Name",
    "Total Sales ($)",
    "Total Profit ($)",
    "Orders"
]

st.dataframe(
    customer_table.style.format({
        "Total Sales ($)": "${:,.2f}",
        "Total Profit ($)": "${:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

# -----------------------------------
# COMPLETE DATASET
# -----------------------------------
st.subheader("📁 Complete Sales Dataset")

st.write(
    f"Showing {len(filtered_df):,} records"
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=400
)

# -----------------------------------
# DOWNLOAD DATA
# -----------------------------------
st.subheader("⬇️ Download Reports")

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        "📥 Download Filtered Sales CSV",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="Filtered_Sales.csv",
        mime="text/csv"
    )

with col2:
    st.download_button(
        "📥 Download Category Summary",
        data=category_table.to_csv(index=False).encode("utf-8"),
        file_name="Category_Summary.csv",
        mime="text/csv"
    )

st.divider()

st.markdown(
    "<center>📊 Superstore Sales Analytics Dashboard | "
    "Built with Python, Streamlit & Plotly</center>",
    unsafe_allow_html=True
)

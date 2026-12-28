import streamlit as st
import pandas as pd
from databricks import sql

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SupplyGuard | Supply Chain Intelligence",
    page_icon="📦",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    h1, h2, h3 {
        color: #ffffff;
    }

    .stMetric {
        background-color: #1c2333;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #30394d;
    }

    div[data-testid="stMetricValue"] {
        color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATABRICKS CONNECTION
# --------------------------------------------------

@st.cache_resource
def get_connection():

    config = st.secrets["databricks"]

    return sql.connect(
        server_hostname=config["server_hostname"],
        http_path=config["http_path"],
        access_token=config["access_token"]
    )


# --------------------------------------------------
# SQL QUERY FUNCTION
# --------------------------------------------------

def run_query(query):

    connection = get_connection()

    with connection.cursor() as cursor:

        cursor.execute(query)

        if cursor.description is None:
            return pd.DataFrame()

        columns = [column[0] for column in cursor.description]

        rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("📦 SupplyGuard")

st.sidebar.caption("Supply Chain Disruption Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Supplier Risk",
        "Product Risk",
        "Financial Impact",
        "Live Shipment Monitoring",
        "Disruption Alerts",
        "Alternative Suppliers"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Powered by Databricks, Apache Kafka, "
    "PySpark, Delta Lake and Streamlit"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📦 SupplyGuard")

st.markdown(
    "### Supply Chain Disruption Early Warning System"
)

st.caption(
    "Monitor supply chain risks, shipment disruptions, "
    "supplier reliability and financial exposure."
)

st.divider()


# --------------------------------------------------
# CONNECTION STATUS
# --------------------------------------------------

try:

    connection_test = run_query("SELECT 1 AS connection_status")

    st.success("Connected to Databricks successfully!")

except Exception as e:

    st.error("Unable to connect to Databricks.")

    st.exception(e)

    st.stop()


# --------------------------------------------------
# EXECUTIVE OVERVIEW
# --------------------------------------------------

if page == "Executive Overview":

    st.header("Executive Overview")

    try:

        kpi_data = run_query("""
            SELECT
                COUNT(*) AS total_orders,
                SUM(CASE
                    WHEN shipment_status IN ('DELAYED', 'LATE')
                    THEN 1 ELSE 0
                END) AS delayed_orders,
                SUM(order_value) AS total_order_value,
                SUM(delayed_order_value) AS delayed_order_value
            FROM workspace.supplyguard_gold.financial_impact
        """)

        supplier_data = run_query("""
            SELECT
                COUNT(*) AS total_suppliers,
                SUM(CASE
                    WHEN supplier_risk_level = 'HIGH'
                    THEN 1 ELSE 0
                END) AS high_risk_suppliers
            FROM workspace.supplyguard_gold.supplier_risk
        """)

        total_orders = int(kpi_data.iloc[0]["total_orders"] or 0)
        delayed_orders = int(kpi_data.iloc[0]["delayed_orders"] or 0)

        total_value = float(kpi_data.iloc[0]["total_order_value"] or 0)
        delayed_value = float(kpi_data.iloc[0]["delayed_order_value"] or 0)

        total_suppliers = int(supplier_data.iloc[0]["total_suppliers"] or 0)
        high_risk_suppliers = int(
            supplier_data.iloc[0]["high_risk_suppliers"] or 0
        )

        delay_rate = (
            delayed_orders / total_orders * 100
            if total_orders > 0 else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Purchase Orders", f"{total_orders:,}")

        col2.metric("Delayed Orders", f"{delayed_orders:,}")

        col3.metric("Delay Rate", f"{delay_rate:.2f}%")

        col4.metric("Total Suppliers", f"{total_suppliers:,}")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Order Status")

            status_data = run_query("""
                SELECT
                    shipment_status,
                    COUNT(*) AS order_count
                FROM workspace.supplyguard_gold.financial_impact
                GROUP BY shipment_status
                ORDER BY order_count DESC
            """)

            st.bar_chart(
                status_data.set_index("shipment_status")
            )

        with col2:

            st.subheader("Supplier Risk Distribution")

            risk_data = run_query("""
                SELECT
                    supplier_risk_level,
                    COUNT(*) AS supplier_count
                FROM workspace.supplyguard_gold.supplier_risk
                GROUP BY supplier_risk_level
            """)

            st.bar_chart(
                risk_data.set_index("supplier_risk_level")
            )

        st.divider()

        st.subheader("Financial Exposure")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Order Value",
            f"₹{total_value:,.0f}"
        )

        col2.metric(
            "Delayed Order Value",
            f"₹{delayed_value:,.0f}"
        )

    except Exception as e:

        st.error(f"Unable to load executive overview: {e}")


# --------------------------------------------------
# SUPPLIER RISK
# --------------------------------------------------

elif page == "Supplier Risk":

    st.header("Supplier Risk Analysis")

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_gold.supplier_risk
            ORDER BY supplier_risk_score DESC
        """)

        st.metric("Total Suppliers", f"{len(data):,}")

        if not data.empty:

            st.subheader("Supplier Risk Distribution")

            risk_counts = (
                data["supplier_risk_level"]
                .value_counts()
                .reset_index()
            )

            risk_counts.columns = ["Risk Level", "Supplier Count"]

            st.bar_chart(
                risk_counts.set_index("Risk Level")
            )

            st.subheader("Supplier Details")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(f"Unable to load supplier data: {e}")


# --------------------------------------------------
# PRODUCT RISK
# --------------------------------------------------

elif page == "Product Risk":

    st.header("Product Risk Analysis")

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_gold.product_risk
            ORDER BY shortage_gap_days DESC
        """)

        st.metric("Products Monitored", f"{len(data):,}")

        if not data.empty:

            st.subheader("Product Risk Distribution")

            risk_counts = (
                data["product_risk_level"]
                .value_counts()
                .reset_index()
            )

            risk_counts.columns = ["Risk Level", "Product Count"]

            st.bar_chart(
                risk_counts.set_index("Risk Level")
            )

            st.subheader("Product Details")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(f"Unable to load product data: {e}")


# --------------------------------------------------
# FINANCIAL IMPACT
# --------------------------------------------------

elif page == "Financial Impact":

    st.header("Financial Impact Analysis")

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_gold.financial_impact
        """)

        total_value = data["order_value"].fillna(0).sum()

        delayed_value = data["delayed_order_value"].fillna(0).sum()

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Order Value",
            f"₹{total_value:,.0f}"
        )

        col2.metric(
            "Delayed Order Value",
            f"₹{delayed_value:,.0f}"
        )

        st.subheader("Financial Impact by Shipment Status")

        chart_data = (
            data.groupby("shipment_status")["delayed_order_value"]
            .sum()
            .reset_index()
        )

        st.bar_chart(
            chart_data.set_index("shipment_status")
        )

        st.subheader("Financial Impact Details")

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:

        st.error(f"Unable to load financial data: {e}")


# --------------------------------------------------
# LIVE SHIPMENT MONITORING
# --------------------------------------------------

elif page == "Live Shipment Monitoring":

    st.header("🚚 Live Shipment Monitoring")

    st.caption(
        "Shipment events received through the Apache Kafka pipeline."
    )

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_silver.kafka_shipment_events_live
            ORDER BY event_timestamp DESC
            LIMIT 500
        """)

        st.metric("Shipment Events Available", f"{len(data):,}")

        if not data.empty:

            st.subheader("Latest Shipment Events")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Shipment Status Distribution")

            status_data = (
                data["status"]
                .value_counts()
                .reset_index()
            )

            status_data.columns = ["Status", "Event Count"]

            st.bar_chart(
                status_data.set_index("Status")
            )

        else:

            st.info("No shipment events are currently available.")

    except Exception as e:

        st.error(f"Unable to load live shipment events: {e}")


# --------------------------------------------------
# DISRUPTION ALERTS
# --------------------------------------------------

elif page == "Disruption Alerts":

    st.header("⚠️ Disruption Alerts")

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_gold.disruption_alerts
            ORDER BY
                CASE disruption_severity
                    WHEN 'CRITICAL' THEN 1
                    WHEN 'HIGH' THEN 2
                    WHEN 'MEDIUM' THEN 3
                    WHEN 'LOW' THEN 4
                    ELSE 5
                END
        """)

        st.metric("Total Disruption Alerts", f"{len(data):,}")

        if not data.empty:

            st.subheader("Alert Severity Distribution")

            severity_data = (
                data["disruption_severity"]
                .value_counts()
                .reset_index()
            )

            severity_data.columns = ["Severity", "Alert Count"]

            st.bar_chart(
                severity_data.set_index("Severity")
            )

            st.subheader("Alert Details")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(f"Unable to load disruption alerts: {e}")


# --------------------------------------------------
# ALTERNATIVE SUPPLIERS
# --------------------------------------------------

elif page == "Alternative Suppliers":

    st.header("🔄 Alternative Supplier Recommendations")

    try:

        data = run_query("""
            SELECT *
            FROM workspace.supplyguard_gold.alternative_supplier_recommendations
            ORDER BY recommendation_rank ASC
        """)

        st.metric(
            "Alternative Supplier Recommendations",
            f"{len(data):,}"
        )

        if not data.empty:

            st.subheader("Recommendations")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(f"Unable to load alternative supplier data: {e}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "SupplyGuard | Supply Chain Disruption Early Warning System"
)

st.caption(
    "Data powered by Databricks SQL Warehouse and Apache Kafka."
)
```

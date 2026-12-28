
import streamlit as st
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SupplyGuard | Supply Chain Intelligence",
    page_icon="📦",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F5F7FB;
    }

    h1, h2, h3 {
        color: #142D4E;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E4EAF2;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
    }

    .status-note {
        background-color: #E8F1FC;
        padding: 14px;
        border-radius: 8px;
        color: #24466D;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("📦 SupplyGuard")
st.sidebar.caption("Supply Chain Intelligence Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Shipment Monitoring",
        "Supplier Risk Analysis",
        "Financial Impact"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Powered by Python | Apache Kafka | Databricks | Delta Lake")

# --------------------------------------------------
# EXECUTIVE OVERVIEW
# --------------------------------------------------

if page == "Executive Overview":

    st.title("Supply Chain Executive Overview")
    st.markdown(
        '<p class="subtitle">Monitor supply chain performance, '
        'disruptions and business exposure.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Purchase Orders", "50,000")
    col2.metric("Delayed Orders", "10,033")
    col3.metric("Delay Rate", "19.50%")
    col4.metric("High / Critical Risk", "7,544")

    st.subheader("Shipment Status Overview")

    status_data = pd.DataFrame({
        "Status": ["On Time", "Delayed", "In Transit"],
        "Orders": [34927, 10033, 5040]
    })

    st.bar_chart(
        status_data,
        x="Status",
        y="Orders",
        color="#2878B5"
    )

    st.subheader("Supplier Risk Distribution")

    supplier_data = pd.DataFrame({
        "Risk Level": ["Low", "Medium"],
        "Suppliers": [359, 141]
    })

    st.bar_chart(
        supplier_data,
        x="Risk Level",
        y="Suppliers",
        color="#E39B45"
    )

    st.info(
        "Metrics shown are from the project's batch analytics snapshot. "
        "Live Databricks integration will be added next."
    )

# --------------------------------------------------
# SHIPMENT MONITORING
# --------------------------------------------------

elif page == "Shipment Monitoring":

    st.title("Shipment Monitoring")
    st.markdown(
        '<p class="subtitle">Monitor shipment events and identify '
        'potential delivery disruptions.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Real-Time Event Monitoring")

    st.info(
        "Kafka producer and Bronze-to-Silver ingestion are implemented. "
        "We will connect this page to the Silver Kafka events table "
        "to display actual shipment updates."
    )

    st.subheader("Streaming Architecture")

    st.markdown("""
    **Shipment Event Producer**

    ↓

    **Apache Kafka — Aiven**

    ↓

    **Databricks Bronze Ingestion**

    ↓

    **Silver Transformation**

    ↓

    **Shipment Monitoring Dashboard**
    """)

# --------------------------------------------------
# SUPPLIER RISK ANALYSIS
# --------------------------------------------------

elif page == "Supplier Risk Analysis":

    st.title("Supplier Risk Analysis")
    st.markdown(
        '<p class="subtitle">Evaluate supplier reliability and '
        'alternative sourcing opportunities.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2 = st.columns(2)

    col1.metric("Total Suppliers", "500")
    col2.metric("Purchase Orders with Alternatives", "13,963")

    supplier_data = pd.DataFrame({
        "Risk Level": ["Low", "Medium"],
        "Suppliers": [359, 141]
    })

    st.subheader("Supplier Risk Distribution")

    st.bar_chart(
        supplier_data,
        x="Risk Level",
        y="Suppliers",
        color="#2878B5"
    )

    st.info(
        "Supplier risk metrics are from the batch analytics snapshot. "
        "Detailed supplier and alternative-supplier tables will be "
        "connected to Databricks Gold next."
    )

# --------------------------------------------------
# FINANCIAL IMPACT
# --------------------------------------------------

elif page == "Financial Impact":

    st.title("Financial Impact Analysis")
    st.markdown(
        '<p class="subtitle">Understand financial exposure '
        'associated with delayed purchase orders.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2 = st.columns(2)

    col1.metric("Total Order Value", "₹327.89 Billion")
    col2.metric("Delayed Order Value", "₹63.95 Billion")

    financial_data = pd.DataFrame({
        "Category": ["Total Order Value", "Delayed Order Value"],
        "Value (₹ Billion)": [327.89, 63.95]
    })

    st.subheader("Order Value Breakdown")

    st.bar_chart(
        financial_data,
        x="Category",
        y="Value (₹ Billion)",
        color="#2878B5"
    )

    st.warning(
        "Delayed order value represents financial exposure, "
        "not confirmed financial loss. Values are based on "
        "the project's synthetic dataset."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.caption("SupplyGuard | Disruption Early Warning System")
